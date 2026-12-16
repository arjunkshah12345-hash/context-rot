# Context rot: measurement, localization (head patching), and a training-free fix.
# Fixed relevant block + question; only irrelevant prefix length varies.
import os, json, math, random, time, sys, traceback
import numpy as np
import torch

MODEL = os.environ.get("MODEL", "Qwen/Qwen2.5-1.5B-Instruct")
OUT = os.environ.get("OUT", "/kaggle/working")
N = int(os.environ.get("N", "48"))
LENS = [int(x) for x in os.environ.get("LENS", "0,1000,2000,4000,8000,16000,30000").split(",")]
PATCH_LEN = int(os.environ.get("PATCH_LEN", "16000"))
K_BLOCK = 8
N_CAL = N // 3
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "log.txt"), "a")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n"); LOG.flush()


DEV = "cpu" if os.environ.get("TEST") else "cuda:0"
if not os.environ.get("TEST"):
    os.system("pip install -q transformers==5.2.0 datasets accelerate 2>&1 | tail -2")
from transformers import AutoTokenizer, AutoModelForCausalLM
from transformers.cache_utils import DynamicCache
if not os.environ.get("TEST"):
    from datasets import load_dataset

random.seed(0); np.random.seed(0); torch.manual_seed(0)
log("model", MODEL, "torch", torch.__version__)
tok = AutoTokenizer.from_pretrained(MODEL)
if os.environ.get("TEST"):
    from transformers import AutoConfig
    c = AutoConfig.from_pretrained(MODEL); c.num_hidden_layers = 3; c.hidden_size = 128; c.intermediate_size = 256
    c.num_attention_heads = 4; c.num_key_value_heads = 2; c.head_dim = 32
    c._attn_implementation = "sdpa"
    model = AutoModelForCausalLM.from_config(c).to(DEV).eval()
else:
    model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float16, device_map=DEV,
                                                 attn_implementation="sdpa").eval()
cfg = model.config
NL, NH = cfg.num_hidden_layers, cfg.num_attention_heads
HD = getattr(cfg, "head_dim", None) or cfg.hidden_size // NH
layers = model.model.layers
log("layers", NL, "heads", NH, "head_dim", HD)

# ---------------- data ----------------
CITIES = """Paris Tokyo London Berlin Madrid Rome Moscow Cairo Sydney Toronto Chicago Boston Dublin Vienna Prague Warsaw Athens Lisbon Oslo Stockholm Helsinki Seoul Beijing Shanghai Mumbai Delhi Bangkok Jakarta Manila Lima Bogota Denver Seattle Houston Dallas Miami Atlanta Phoenix Austin Detroit Montreal Vancouver Melbourne Auckland Nairobi Lagos Istanbul Dubai Tehran Baghdad Havana Brussels Amsterdam Geneva Zurich Munich Hamburg Milan Venice Florence Naples Barcelona Seville Valencia Kyoto Osaka Singapore Boston Oxford Cambridge Glasgow Edinburgh Liverpool Manchester""".split()
CITIES = sorted({c for c in CITIES if len(tok.encode(" " + c, add_special_tokens=False)) == 1})
CITY_TOK = {c: tok.encode(" " + c, add_special_tokens=False)[0] for c in CITIES}
log("single-token cities", len(CITIES))
FIRST = "Aria Bram Cleo Dax Elio Faye Gus Hana Ivo Jun Kian Lena Milo Nia Otto Pia Quin Rhea Saul Tara Uma Vik Wren Xena Yuri Zane Abel Bea Cyrus Dina Ezra Flor Gia Hugo Iris Joel Kai Lior Mae Nico".split()
LAST = "Ashby Brandt Corvin Dorsey Elling Fenwick Garza Holt Ingram Jarvis Kessler Lowry Marsh Nolan Okafor Pryce Quill Rourke Sato Thorne Ulrich Vance Whitlock Xu Yates Zeller Abbott Bishop Crane Doyle".split()


def rand_name(rng, exclude):
    while True:
        n = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        if n not in exclude:
            return n


if os.environ.get("TEST"):
    wiki_text = "The quick brown fox jumps over the lazy dog near the old river bank. " * 3000
else:
    wiki = load_dataset("Salesforce/wikitext", "wikitext-103-raw-v1", split="train[:20%]")
    wiki_text = " ".join(t.strip() for t in wiki["text"] if len(t.strip()) > 200)
wiki_ids = tok.encode(wiki_text[:3_000_000], add_special_tokens=False)
log("wiki tokens", len(wiki_ids))


def make_filler(kind, ntok, rng, exclude):
    if ntok == 0:
        return ""
    if kind == "text":
        s = rng.randrange(0, len(wiki_ids) - ntok - 1)
        return tok.decode(wiki_ids[s:s + ntok])
    lines, cur = [], 0
    while cur < ntok:
        ln = f"- {rand_name(rng, exclude)} lives in {rng.choice(CITIES)}."
        lines.append(ln); cur += len(tok.encode(ln + "\n", add_special_tokens=False))
    return "Earlier records:\n" + "\n".join(lines)


samples = []
rng0 = random.Random(1)
for i in range(N):
    names = set()
    while len(names) < K_BLOCK:
        names.add(rand_name(rng0, names))
    names = list(names)
    cities = rng0.sample(CITIES, K_BLOCK)
    t = rng0.randrange(K_BLOCK)
    samples.append(dict(names=names, cities=cities, t=t, seed=1000 + i))


def build(sample, kind, ntok):
    rng = random.Random(sample["seed"] * 7 + ntok + (0 if kind == "text" else 3))
    filler = make_filler(kind, ntok, rng, set(sample["names"]))
    block = "\n".join(f"- {n} lives in {c}." for n, c in zip(sample["names"], sample["cities"]))
    target_line = f"- {sample['names'][sample['t']]} lives in {sample['cities'][sample['t']]}."
    q = f"Question: Which city does {sample['names'][sample['t']]} live in? Answer with just the city name."
    user = (filler + "\n\n" if filler else "") + "Current records:\n" + block + "\n\n" + q
    text = tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False,
                                   add_generation_prompt=True) + "City:"
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    ids, offs = enc["input_ids"], enc["offset_mapping"]
    qpos = text.rindex("Question:")
    ls = text.rindex(target_line); le = ls + len(target_line)
    s_start = next(i for i, (a, b) in enumerate(offs) if a >= qpos)
    span = [i for i, (a, b) in enumerate(offs) if b > ls and a < le]
    return ids, s_start, span, CITY_TOK[sample["cities"][sample["t"]]]


def set_attn(impl):
    model.config._attn_implementation = impl
    for l in layers:
        l.self_attn.config._attn_implementation = impl


# ---------------- hooks ----------------
HOOK = {"mode": None}


def o_pre(li):
    def f(mod, args):
        x = args[0]
        if HOOK["mode"] == "record":
            HOOK["rec"][li] = x[0, -1].detach().float().cpu()
        elif HOOK["mode"] == "patch" and HOOK["layer"] == li:
            x = x.clone()
            h = HOOK["head"]
            sl = slice(None) if h is None else slice(h * HD, (h + 1) * HD)
            x[0, -1, sl] = HOOK["src"][li][sl].to(x.dtype).to(x.device)
            return (x,) + tuple(args[1:])
    return f


def q_post(li):
    def f(mod, args, out):
        if HOOK["mode"] == "sharpen" and li in HOOK["heads"]:
            out = out.clone()
            for h in HOOK["heads"][li]:
                out[..., h * HD:(h + 1) * HD] *= HOOK["beta"]
            return out
    return f


for li, l in enumerate(layers):
    l.self_attn.o_proj.register_forward_pre_hook(o_pre(li))
    l.self_attn.q_proj.register_forward_hook(q_post(li))


@torch.no_grad()
def run(ids, s_start, span, ans, want_attn=True, record=False):
    x = torch.tensor([ids], device=DEV)
    cache = DynamicCache()
    set_attn("sdpa"); HOOK["mode"] = None
    model(x[:, :s_start], past_key_values=cache, use_cache=True)
    if want_attn:
        set_attn("eager")
    if record:
        HOOK["mode"] = "record"; HOOK["rec"] = {}
    o = model(x[:, s_start:], past_key_values=cache, use_cache=True, output_attentions=want_attn)
    HOOK["mode"] = None
    lp = torch.log_softmax(o.logits[0, -1].float(), -1)
    res = dict(lp=lp[ans].item(), correct=int(lp.argmax().item() == ans))
    if want_attn:
        mass = np.zeros((NL, NH)); ent = np.zeros((NL, NH))
        for li, a in enumerate(o.attentions):
            a = a[0, :, -1].float()
            mass[li] = a[:, span].sum(-1).cpu().numpy()
            ent[li] = (-(a * torch.log(a + 1e-12)).sum(-1)).cpu().numpy()
        res["mass"] = mass; res["ent"] = ent
    set_attn("sdpa")
    return res, cache, (dict(HOOK["rec"]) if record else None)


@torch.no_grad()
def suffix_lp(cache, ids, s_start, ans):
    cache.crop(s_start)
    o = model(torch.tensor([ids[s_start:]], device=DEV), past_key_values=cache, use_cache=True)
    lp = torch.log_softmax(o.logits[0, -1].float(), -1)
    return lp[ans].item(), int(lp.argmax().item() == ans)


@torch.no_grad()
def last_lp(cache, ids, ans):
    cache.crop(len(ids) - 1)
    o = model(torch.tensor([ids[-1:]], device=DEV), past_key_values=cache, use_cache=True)
    return torch.log_softmax(o.logits[0, -1].float(), -1)[ans].item()


def save(obj, name):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f)


# ---------------- Phase A: curves + attention ----------------
t0 = time.time()
A = {}  # A[kind][L] = list of per-sample dicts
clean_rec = {}
for kind in ["dist", "text"]:
    A[kind] = {}
    for L in LENS:
        rows = []
        for i, s in enumerate(samples):
            ids, s0, span, ans = build(s, kind, L)
            try:
                r, cache, rec = run(ids, s0, span, ans, record=(L == 0 and kind == "dist"))
            except torch.cuda.OutOfMemoryError:
                log("OOM", kind, L); torch.cuda.empty_cache(); break
            if rec is not None:
                clean_rec[i] = rec
            r["ntok"] = len(ids)
            rows.append(r); del cache
        if not rows:
            continue
        A[kind][L] = rows
        acc = np.mean([r["correct"] for r in rows]); lp = np.mean([r["lp"] for r in rows])
        log(f"[A] {kind:4s} L={L:6d} ntok~{int(np.mean([r['ntok'] for r in rows])):6d} acc={acc:.3f} lp={lp:.3f} t={time.time()-t0:.0f}s")
    torch.cuda.empty_cache()

summary = {"model": MODEL, "lens": LENS, "N": N, "curves": {}, "mass": {}, "ent": {}}
for kind in A:
    summary["curves"][kind] = {L: dict(acc=float(np.mean([r["correct"] for r in rows])),
                                       lp=float(np.mean([r["lp"] for r in rows])),
                                       ntok=float(np.mean([r["ntok"] for r in rows])))
                               for L, rows in A[kind].items()}
    summary["mass"][kind] = {L: np.mean([r["mass"] for r in rows], 0).tolist() for L, rows in A[kind].items()}
    summary["ent"][kind] = {L: np.mean([r["ent"] for r in rows], 0).tolist() for L, rows in A[kind].items()}
save(summary, "summary.json")

# retrieval heads: chosen on calibration samples at L=0 (dist)
cal_mass = np.mean([A["dist"][0][i]["mass"] for i in range(N_CAL)], 0)
order = np.dstack(np.unravel_index(np.argsort(-cal_mass, axis=None), cal_mass.shape))[0]
ret_heads = [tuple(map(int, x)) for x in order[:32]]
log("top retrieval heads (layer,head,mass):", [(l, h, round(float(cal_mass[l, h]), 3)) for l, h in ret_heads[:12]])

# does retrieval-head mass predict failure at long L?
for kind in A:
    for L, rows in A[kind].items():
        m = [np.mean([r["mass"][l][h] for l, h in ret_heads[:8]]) for r in rows]
        c = [r["correct"] for r in rows]
        if 0 < np.mean(c) < 1:
            mc = np.mean([mm for mm, cc in zip(m, c) if cc]); mw = np.mean([mm for mm, cc in zip(m, c) if not cc])
            log(f"[A] {kind} L={L} top8 mass correct={mc:.3f} wrong={mw:.3f}")
        summary.setdefault("ret_mass", {}).setdefault(kind, {})[L] = float(np.mean(m))
summary["ret_heads"] = ret_heads
save(summary, "summary.json")

# ---------------- Phase B: patching (dist, PATCH_LEN) ----------------
PL = PATCH_LEN if PATCH_LEN in A["dist"] else max(A["dist"])
eval_idx = list(range(N_CAL, N))
patch_layer = np.zeros(NL); patch_head = np.zeros((NL, NH)); nP = 0
for i in eval_idx:
    s = samples[i]
    ids, s0, span, ans = build(s, "dist", PL)
    clean_lp = A["dist"][0][i]["lp"]
    r, cache, _ = run(ids, s0, span, ans, want_attn=False)
    base = r["lp"]
    gap = clean_lp - base
    if gap < float(os.environ.get("GAP_MIN", "0.5")):
        del cache; continue
    HOOK.update(mode="patch", src=clean_rec[i])
    for li in range(NL):
        HOOK.update(layer=li, head=None)
        patch_layer[li] += (last_lp(cache, ids, ans) - base) / gap
        for h in range(NH):
            HOOK.update(layer=li, head=h)
            patch_head[li, h] += (last_lp(cache, ids, ans) - base) / gap
    HOOK["mode"] = None
    nP += 1; del cache
    log(f"[B] sample {i} gap={gap:.2f} done ({nP}) t={time.time()-t0:.0f}s")
if nP:
    patch_layer /= nP; patch_head /= nP
    summary["patch"] = dict(L=PL, n=nP, layer=patch_layer.tolist(), head=patch_head.tolist())
    top = np.dstack(np.unravel_index(np.argsort(-patch_head, axis=None), patch_head.shape))[0][:12]
    log("[B] top patch heads:", [(int(l), int(h), round(float(patch_head[l, h]), 3)) for l, h in top])
    log("[B] layer recovery:", [round(float(x), 2) for x in patch_layer])
save(summary, "summary.json")

# ---------------- Phase C: sharpening interventions ----------------
def heads_dict(hs):
    d = {}
    for l, h in hs:
        d.setdefault(l, []).append(h)
    return d


rngh = random.Random(5)
all_pairs = [(l, h) for l in range(NL) for h in range(NH)]
variants = [("none", {}, 1.0)]
for k in [4, 8, 16]:
    for b in [1.25, 1.5, 2.0]:
        variants.append((f"ret{k}_b{b}", heads_dict(ret_heads[:k]), b))
    variants.append((f"rand{k}_b1.5", heads_dict(rngh.sample(all_pairs, min(k, len(all_pairs)))), 1.5))
for b in [1.1, 1.25, 1.5]:
    variants.append((f"all_b{b}", heads_dict(all_pairs), b))
variants.append(("ret8_log", heads_dict(ret_heads[:8]), "log"))
variants.append(("ret16_log", heads_dict(ret_heads[:16]), "log"))

C = {}
for kind in ["dist", "text"]:
    for L in [x for x in [0, 4000, 16000, 30000] if x in A[kind]]:
        acc = {v[0]: [] for v in variants}; lps = {v[0]: [] for v in variants}
        for i in eval_idx:
            ids, s0, span, ans = build(samples[i], kind, L)
            r, cache, _ = run(ids, s0, span, ans, want_attn=False)
            n0 = A[kind][0][i]["ntok"]
            for name, hd, b in variants:
                beta = (math.log(len(ids)) / math.log(n0)) if b == "log" else b
                HOOK.update(mode="sharpen", heads=hd, beta=beta) if hd else HOOK.update(mode=None)
                lp, c = suffix_lp(cache, ids, s0, ans)
                acc[name].append(c); lps[name].append(lp)
            HOOK["mode"] = None; del cache
        C.setdefault(kind, {})[L] = {n: dict(acc=float(np.mean(acc[n])), lp=float(np.mean(lps[n]))) for n in acc}
        best = sorted(C[kind][L].items(), key=lambda kv: -kv[1]["acc"])[:6]
        log(f"[C] {kind} L={L} base={C[kind][L]['none']} best={best}")
        summary["interv"] = C; save(summary, "summary.json")
log("DONE", time.time() - t0)
