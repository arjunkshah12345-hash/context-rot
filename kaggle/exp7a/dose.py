# Exp5: is source-context damage about preceding-text GENRE (fixed records anchor w/ unrelated names) or specific distractors? Exp4: Does the recomputation-free mean-shift correction transfer (across filler kind / target length), and does a fixed cacheable anchor prefix fix the S=0 case?
import os, json, math, random, time
import numpy as np
import torch

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
TEST = bool(os.environ.get("TEST"))
DEV = "cpu" if TEST else "cuda:0"
OUT = os.environ.get("OUT", "/kaggle/working")
N_CAL = int(os.environ.get("N_CAL", "16"))
N_EVAL = int(os.environ.get("N_EVAL", "48"))
ANCHOR_N = int(os.environ.get("ANCHOR", "2000"))
SAME_N = int(os.environ.get("SAME", "2000"))
TARGETS = [int(x) for x in os.environ.get("TARGETS", "8000,30000").split(",")]
KINDS = os.environ.get("KINDS", "near").split(",")
MODELS = os.environ.get("MODELS", "Qwen/Qwen2.5-1.5B-Instruct,ibm-granite/granite-3.3-2b-instruct").split(",")
CH = int(os.environ.get("CHUNK", "1024"))
K_BLOCK = 8
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "log.txt"), "a")


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


if not TEST:
    os.system("pip install -q transformers==5.2.0 datasets accelerate 2>&1 | tail -2")
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
from transformers.cache_utils import DynamicCache

CITIES = sorted(set("""Paris Tokyo London Berlin Madrid Rome Moscow Cairo Sydney Toronto Chicago Boston Dublin Vienna Prague Warsaw Athens Lisbon Oslo Stockholm Helsinki Seoul Beijing Shanghai Mumbai Delhi Bangkok Jakarta Manila Lima Bogota Denver Seattle Houston Dallas Miami Atlanta Phoenix Austin Detroit Montreal Vancouver Melbourne Auckland Nairobi Lagos Istanbul Dubai Tehran Baghdad Havana Brussels Amsterdam Geneva Zurich Munich Hamburg Milan Venice Florence Naples Barcelona Seville Valencia Kyoto Osaka Singapore Oxford Cambridge Glasgow Edinburgh Liverpool Manchester""".split()))
FIRST = "Aria Bram Cleo Dax Elio Faye Gus Hana Ivo Jun Kian Lena Milo Nia Otto Pia Quin Rhea Saul Tara Uma Vik Wren Xena Yuri Zane Abel Bea Cyrus Dina Ezra Flor Gia Hugo Iris Joel Kai Lior Mae Nico".split()
LAST = "Ashby Brandt Corvin Dorsey Elling Fenwick Garza Holt Ingram Jarvis Kessler Lowry Marsh Nolan Okafor Pryce Quill Rourke Sato Thorne Ulrich Vance Whitlock Xu Yates Zeller Abbott Bishop Crane Doyle".split()
if TEST:
    WIKI = "The quick brown fox jumps over the lazy dog near the old river bank. " * 3000
else:
    from datasets import load_dataset
    w = load_dataset("Salesforce/wikitext", "wikitext-103-raw-v1", split="train[:20%]")
    WIKI = " ".join(t.strip() for t in w["text"] if len(t.strip()) > 200)[:3_000_000]


def rand_name(rng, excl):
    while True:
        n = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        if n not in excl:
            return n


def rotate_half(x):
    return torch.cat((-x[..., x.shape[-1] // 2:], x[..., : x.shape[-1] // 2]), dim=-1)


def run_model(MODEL):
    tok = AutoTokenizer.from_pretrained(MODEL)
    if TEST:
        c = AutoConfig.from_pretrained(MODEL); c.num_hidden_layers = 3; c.hidden_size = 128
        c.intermediate_size = 256; c.num_attention_heads = 4; c.num_key_value_heads = 2; c.head_dim = 32
        model = AutoModelForCausalLM.from_config(c).to(DEV).eval()
    else:
        model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float16, device_map=DEV,
                                                     attn_implementation="sdpa").eval()
    NL = model.config.num_hidden_layers
    rot_emb = model.model.rotary_emb
    ctok = {c: tok.encode(" " + c, add_special_tokens=False) for c in CITIES}
    wiki_ids = tok.encode(WIKI, add_special_tokens=False)
    A0 = len(wiki_ids) // 2
    ANCHOR = tok.decode(wiki_ids[A0:A0 + ANCHOR_N])
    log(f"=== {MODEL} layers={NL}")

    rng0 = random.Random(1)
    samples = []
    for i in range(N_CAL + N_EVAL):
        names = set()
        while len(names) < K_BLOCK:
            names.add(rand_name(rng0, names))
        samples.append(dict(names=list(names), cities=rng0.sample(CITIES, K_BLOCK), t=rng0.randrange(K_BLOCK), seed=5000 + i))

    def filler(kind, ntok, rng, s):
        if ntok == 0:
            return ""
        if kind.startswith("mix"):  # mix:<p>:<which>  fraction p of lines are near-misses sharing first/last/both name
            _, p, which = kind.split(":"); p = float(p)
            lines, cur = [], 0
            while cur < ntok:
                nm = rand_name(rng, set(s["names"]))
                if rng.random() < p:
                    f_, l_ = nm.split()
                    # "all*": competitors of a random block entity (query-agnostic); else of the queried target
                    tf, tl = s["names"][rng.randrange(len(s["names"])) if which.startswith("all") else s["t"]].split()
                    which_ = which[3:] or "both" if which.startswith("all") else which
                    w = which_ if which_ != "both" else ("first" if rng.random() < 0.5 else "last")
                    nm = f"{tf} {l_}" if w == "first" else f"{f_} {tl}"
                    if nm in s["names"]:
                        continue
                ln = f"- {nm} lives in {rng.choice(CITIES)}."
                lines.append(ln); cur += len(tok.encode(ln + "\n", add_special_tokens=False))
            return "Earlier records:\n" + "\n".join(lines)
        if kind == "text":
            a = rng.randrange(0, len(wiki_ids) - ntok - 1); return tok.decode(wiki_ids[a:a + ntok])
        tf, tl = s["names"][s["t"]].split()
        lines, cur = [], 0
        while cur < ntok:
            nm = rand_name(rng, set(s["names"]))
            if kind == "near":
                f_, l_ = nm.split(); nm = f"{tf} {l_}" if rng.random() < 0.5 else f"{f_} {tl}"
                if nm in s["names"]:
                    continue
            ln = f"- {nm} lives in {rng.choice(CITIES)}."
            lines.append(ln); cur += len(tok.encode(ln + "\n", add_special_tokens=False))
        return "Earlier records:\n" + "\n".join(lines)

    def build(s, kind, L, alt=0, pre=None):
        rng = random.Random(s["seed"] * 7 + L + 99991 * alt + sum(map(ord, kind)))
        f = pre if pre is not None else filler(kind, L, rng, s)
        block = "Current records:\n" + "\n".join(f"- {n} lives in {c}." for n, c in zip(s["names"], s["cities"]))
        tline = f"- {s['names'][s['t']]} lives in {s['cities'][s['t']]}."
        q = f"\n\nQuestion: Which city does {s['names'][s['t']]} live in? Answer with just the city name."
        text = tok.apply_chat_template([{"role": "user", "content": (f + "\n\n" if f else "") + block + q}],
                                       tokenize=False, add_generation_prompt=True) + "City:"
        enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
        ids, offs = enc["input_ids"], enc["offset_mapping"]
        bc = text.index("Current records:"); qc = text.rindex("Question:")
        b0 = next(i for i, (a, _) in enumerate(offs) if a >= bc)
        s0 = next(i for i, (a, _) in enumerate(offs) if a >= qc)
        ts = text.rindex(tline); te = ts + len(tline)
        tgt = [i - b0 for i, (a, b) in enumerate(offs) if b > ts and a < te]
        return dict(ids=ids, b0=b0, s0=s0, tgt=tgt, ans=ctok[s["cities"][s["t"]]])

    @torch.no_grad()
    def prefill(ids, n):
        c = DynamicCache()
        for a in range(0, n, CH):
            b = min(n, a + CH)
            model(torch.tensor([ids[a:b]], device=DEV), past_key_values=c, use_cache=True, logits_to_keep=1,
                  position_ids=torch.arange(a, b, device=DEV)[None])
        return [(l.keys, l.values) for l in c.layers]

    @torch.no_grad()
    def rot(k, pos):  # rotate keys k [1,h,n,d] by per-token angle positions pos [n] (can be negative)
        p = pos.to(k.device).long()[None]
        cos, sin = rot_emb(k.float(), p)
        cos, sin = cos[:, None].float(), sin[:, None].float()
        kf = k.float()
        return kf * cos + rotate_half(kf) * sin

    def block_kv(kv, b0, s0):  # pre-RoPE (un-rotated) keys and values of the block, fp32
        pos = torch.arange(b0, s0)
        return [(rot(k[:, :, b0:s0], -pos), v[:, :, b0:s0].float()) for k, v in kv]

    @torch.no_grad()
    def score(kv, suffix, pos, ans):
        c = DynamicCache()
        for li, (k, v) in enumerate(kv):
            c.update(k, v, li)
        ids = suffix + ans[:-1]
        o = model(torch.tensor([ids], device=DEV), past_key_values=c, use_cache=True,
                  position_ids=torch.arange(pos, pos + len(ids), device=DEV)[None], logits_to_keep=len(ans))
        lp = torch.log_softmax(o.logits[0].float(), -1)
        a = torch.tensor(ans, device=DEV)
        r = (lp[torch.arange(len(ans)), a].sum().item(), int((lp.argmax(-1) == a).all().item()))
        for l in c.layers:  # truncate back so caller's tensors are untouched
            pass
        return r


    DOSE = {"P0": "mix:0:both", "P02": "mix:0.02:both", "P10": "mix:0.1:both", "P30": "mix:0.3:both",
            "P100": "mix:1:both", "FIRST": "mix:1:first", "LAST": "mix:1:last", "ALL": "mix:1:all"}
    # cond "X@n" = dose X with an n-token prefix (default SAME_N)
    CONDS = os.environ.get("CONDS", "S0,P100,ALL,ALL@250,ALL@500,P100@250,P100@500").split(",")
    MODES = ["raw", "own", "xLT"]

    def source(s, kind, cond):
        if cond == "S0":
            return build(s, kind, 0, alt=1)
        c, n = (cond.split("@") + [SAME_N])[:2]
        pre = filler(DOSE[c], int(n), random.Random(s["seed"] * 13 + 5), s)
        return build(s, kind, 0, pre=pre)

    t0 = time.time()
    CFG = [(k, L) for k in KINDS for L in TARGETS]
    # ---- calibration: sums of source / target pre-RoPE K,V per (layer, head, dim) for every (kind, LT, cond) ----
    ST = {}
    for kind, LT in CFG:
        for i in range(N_CAL):
            s = samples[i]
            lg = build(s, kind, LT)
            KLb = block_kv(prefill(lg["ids"], lg["s0"]), lg["b0"], lg["s0"])
            for cond in CONDS:
                sr = source(s, kind, cond)
                if sr["ids"][sr["b0"]:] != lg["ids"][lg["b0"]:]:
                    continue
                KSb = block_kv(prefill(sr["ids"], sr["s0"]), sr["b0"], sr["s0"])
                st = ST.setdefault((kind, LT, cond), dict(n=0, sx=[[0, 0] for _ in range(NL)], sy=[[0, 0] for _ in range(NL)],
                                                         yn=[[0, 0] for _ in range(NL)]))
                for li in range(NL):
                    for j in range(2):
                        x = KSb[li][j][0]; y = KLb[li][j][0]
                        st["sx"][li][j] = st["sx"][li][j] + x.sum(1); st["sy"][li][j] = st["sy"][li][j] + y.sum(1)
                        st["yn"][li][j] = st["yn"][li][j] + y.norm(dim=-1).sum().item()
                st["n"] += KSb[0][0].shape[2]
            del KLb
            torch.cuda.empty_cache() if not TEST else None
        log(f"[cal] {kind} LT={LT} t={time.time()-t0:.0f}s")

    def shift_from(keys):
        keys = [k for k in keys if k in ST]
        if not keys:
            return None
        n = sum(ST[k]["n"] for k in keys)
        return [[((sum(ST[k]["sy"][li][j] for k in keys) - sum(ST[k]["sx"][li][j] for k in keys)) / n)[None, :, None, :]
                 for j in range(2)] for li in range(NL)]

    def other(lst, x):
        o = [y for y in lst if y != x]
        return o[0] if o else None

    # save raw shift vectors + relative magnitudes for offline analysis
    shifts_np, rel = {}, {}
    for key in ST:
        sh = shift_from([key])
        nm = f"{key[0]}_{key[1]}_{key[2]}"
        shifts_np[nm] = np.stack([np.stack([sh[li][j][0, :, 0].cpu().numpy() for j in range(2)]) for li in range(NL)])
        rel[nm] = [[float(sh[li][j].norm(dim=-1).mean().item() / (ST[key]["yn"][li][j] / ST[key]["n"] / sh[li][j].shape[1]))
                    for j in range(2)] for li in range(NL)]

    res = {"rel_shift_norm": rel}
    for kind, LT in CFG:
        corr = {}
        for cond in CONDS:
            ok, ol = other(KINDS, kind), other(TARGETS, LT)
            corr[(cond, "own")] = shift_from([(kind, LT, cond)])
            corr[(cond, "xkind")] = shift_from([(ok, LT, cond)]) if ok else None
            corr[(cond, "xLT")] = shift_from([(kind, ol, cond)]) if ol else None
            corr[(cond, "loo")] = shift_from([(k, L, cond) for k, L in CFG if (k, L) != (kind, LT)])
        rows = []
        for i in range(N_CAL, N_CAL + N_EVAL):
            s = samples[i]
            lg = build(s, kind, LT)
            bl, sl = lg["b0"], lg["s0"]; suffix = lg["ids"][sl:]; ans = lg["ans"]
            KL = prefill(lg["ids"], sl)
            orig = [(k[:, :, bl:sl].clone(), v[:, :, bl:sl].clone()) for k, v in KL]
            posL = torch.arange(bl, sl)
            row = {"long": score(KL, suffix, sl, ans)}
            tg = torch.tensor(lg["tgt"])
            for cond in CONDS:
                sr = source(s, kind, cond)
                if sr["ids"][sr["b0"]:] != lg["ids"][bl:]:
                    continue
                KSb = block_kv(prefill(sr["ids"], sr["s0"]), sr["b0"], sr["s0"])
                for mode in MODES:
                    c = None if mode == "raw" else corr[(cond, mode)]
                    if mode != "raw" and c is None:
                        continue
                    for scope in ["block", "tgt"]:
                        idx = torch.arange(sl - bl) if scope == "block" else tg
                        for li, (k, v) in enumerate(KL):
                            kp, vp = KSb[li]
                            if c is not None:
                                kp = kp + c[li][0]; vp = vp + c[li][1]
                            kr = rot(kp, posL).to(k.dtype)
                            k[:, :, bl + idx] = kr[:, :, idx]; v[:, :, bl + idx] = vp[:, :, idx].to(v.dtype)
                        row[f"{cond}_{mode}_{scope}"] = score(KL, suffix, sl, ans)
                        for li, (k, v) in enumerate(KL):
                            k[:, :, bl:sl] = orig[li][0]; v[:, :, bl:sl] = orig[li][1]
                del KSb
            rows.append(row)
            del KL, orig
            torch.cuda.empty_cache() if not TEST else None
        keys = rows[0].keys()
        agg = {k: dict(acc=float(np.mean([r[k][1] for r in rows if k in r])), lp=float(np.mean([r[k][0] for r in rows if k in r])),
                       n=sum(k in r for r in rows)) for k in keys}
        res[f"{kind}_{LT}"] = dict(agg=agg, rows=rows)
        log(f"[{kind} LT={LT} t={time.time()-t0:.0f}s] long acc={agg['long']['acc']:.2f} lp={agg['long']['lp']:.3f} n={agg['long']['n']}")
        for cond in CONDS:
            for scope in ["block", "tgt"]:
                line = "  ".join(f"{m}:{agg[f'{cond}_{m}_{scope}']['acc']:.2f}/{agg[f'{cond}_{m}_{scope}']['lp']:.2f}"
                                 for m in MODES if f"{cond}_{m}_{scope}" in agg)
                log(f"   {cond:4s} {scope:5s} {line}")
    np.savez_compressed(os.path.join(OUT, f"shifts_{MODEL.replace('/', '_')}.npz"), **shifts_np)
    del model; torch.cuda.empty_cache() if not TEST else None
    return res


ALL = {}
for m in MODELS:
    try:
        ALL[m] = run_model(m)
    except Exception as e:
        import traceback; log("FAILED", m, repr(e)); log(traceback.format_exc())
    json.dump(ALL, open(os.path.join(OUT, "dose7.json"), "w"))
log("DONE")
