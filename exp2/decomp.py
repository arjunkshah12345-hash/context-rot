# Exp2: causal write-vs-read decomposition of context rot via RoPE-corrected KV transplants.
import os, json, math, random, time
import numpy as np
import torch

TEST = bool(os.environ.get("TEST"))
DEV = "cpu" if TEST else "cuda:0"
OUT = os.environ.get("OUT", "/kaggle/working")
N = int(os.environ.get("N", "48"))
LENS = [int(x) for x in os.environ.get("LENS", "8000,16000,30000").split(",")]
MODELS = os.environ.get("MODELS", "Qwen/Qwen2.5-1.5B-Instruct,ibm-granite/granite-3.3-2b-instruct,Qwen/Qwen2.5-3B-Instruct").split(",")
K_BLOCK = 8
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "log.txt"), "a")


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


if not TEST:
    os.system("pip install -q transformers==5.2.0 datasets accelerate 2>&1 | tail -2")
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
from transformers.cache_utils import DynamicCache

CITIES_ALL = """Paris Tokyo London Berlin Madrid Rome Moscow Cairo Sydney Toronto Chicago Boston Dublin Vienna Prague Warsaw Athens Lisbon Oslo Stockholm Helsinki Seoul Beijing Shanghai Mumbai Delhi Bangkok Jakarta Manila Lima Bogota Denver Seattle Houston Dallas Miami Atlanta Phoenix Austin Detroit Montreal Vancouver Melbourne Auckland Nairobi Lagos Istanbul Dubai Tehran Baghdad Havana Brussels Amsterdam Geneva Zurich Munich Hamburg Milan Venice Florence Naples Barcelona Seville Valencia Kyoto Osaka Singapore Oxford Cambridge Glasgow Edinburgh Liverpool Manchester""".split()
FIRST = "Aria Bram Cleo Dax Elio Faye Gus Hana Ivo Jun Kian Lena Milo Nia Otto Pia Quin Rhea Saul Tara Uma Vik Wren Xena Yuri Zane Abel Bea Cyrus Dina Ezra Flor Gia Hugo Iris Joel Kai Lior Mae Nico".split()
LAST = "Ashby Brandt Corvin Dorsey Elling Fenwick Garza Holt Ingram Jarvis Kessler Lowry Marsh Nolan Okafor Pryce Quill Rourke Sato Thorne Ulrich Vance Whitlock Xu Yates Zeller Abbott Bishop Crane Doyle".split()

if TEST:
    WIKI = "The quick brown fox jumps over the lazy dog near the old river bank. " * 3000
else:
    from datasets import load_dataset
    w = load_dataset("Salesforce/wikitext", "wikitext-103-raw-v1", split="train[:20%]")
    WIKI = " ".join(t.strip() for t in w["text"] if len(t.strip()) > 200)[:3_000_000]


def rand_name(rng, exclude):
    while True:
        n = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        if n not in exclude:
            return n


def rotate_half(x):
    x1, x2 = x[..., : x.shape[-1] // 2], x[..., x.shape[-1] // 2:]
    return torch.cat((-x2, x1), dim=-1)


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
    cities = sorted(set(CITIES_ALL))
    ctok = {c: tok.encode(" " + c, add_special_tokens=False) for c in cities}
    wiki_ids = tok.encode(WIKI, add_special_tokens=False)
    log(f"=== {MODEL} layers={NL} cities={len(cities)}")

    rng0 = random.Random(1)
    samples = []
    for i in range(N):
        names = set()
        while len(names) < K_BLOCK:
            names.add(rand_name(rng0, names))
        samples.append(dict(names=list(names), cities=rng0.sample(cities, K_BLOCK), t=rng0.randrange(K_BLOCK), seed=1000 + i))

    def filler(kind, ntok, rng, excl):
        if ntok == 0:
            return ""
        if kind == "text":
            s = rng.randrange(0, len(wiki_ids) - ntok - 1); return tok.decode(wiki_ids[s:s + ntok])
        lines, cur = [], 0
        tf, tlast = NEAR["t"].split() if kind == "near" else (None, None)
        while cur < ntok:
            nm = rand_name(rng, excl)
            if kind == "near":
                f_, l_ = nm.split()
                nm = f"{tf} {l_}" if rng.random() < 0.5 else f"{f_} {tlast}"
                if nm in excl:
                    continue
            ln = f"- {nm} lives in {rng.choice(cities)}."
            lines.append(ln); cur += len(tok.encode(ln + "\n", add_special_tokens=False))
        return "Earlier records:\n" + "\n".join(lines)

    def build(s, kind, L, alt=0):
        NEAR["t"] = s["names"][s["t"]]
        rng = random.Random(s["seed"] * 7 + L + (0 if kind == "text" else 3) + 99991 * alt)
        f = filler(kind, L, rng, set(s["names"]))
        block = "Current records:\n" + "\n".join(f"- {n} lives in {c}." for n, c in zip(s["names"], s["cities"]))
        tl = f"- {s['names'][s['t']]} lives in {s['cities'][s['t']]}."
        q = f"\n\nQuestion: Which city does {s['names'][s['t']]} live in? Answer with just the city name."
        user = (f + "\n\n" if f else "") + block + q
        text = tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False, add_generation_prompt=True) + "City:"
        enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
        ids, offs = enc["input_ids"], enc["offset_mapping"]
        bc = text.index("Current records:"); qc = text.rindex("Question:")
        uc = text.index(user[:20]) if f else bc  # start of user content
        b0 = next(i for i, (a, _) in enumerate(offs) if a >= bc)
        s0 = next(i for i, (a, _) in enumerate(offs) if a >= qc)
        f0 = next(i for i, (a, _) in enumerate(offs) if a >= uc)
        tls = text.rindex(tl); tle = tls + len(tl)
        tgt = [i for i, (a, b) in enumerate(offs) if b > tls and a < tle]
        return dict(ids=ids, f0=f0, b0=b0, s0=s0, tgt=tgt, ans=ctok[s["cities"][s["t"]]])

    @torch.no_grad()
    def prefill(ids, n):
        c = DynamicCache()
        CH = int(os.environ.get("CHUNK", "1024"))
        for a in range(0, n, CH):
            b = min(n, a + CH)
            model(torch.tensor([ids[a:b]], device=DEV), past_key_values=c, use_cache=True, logits_to_keep=1,
                  position_ids=torch.arange(a, b, device=DEV)[None])
        return [(l.keys, l.values) for l in c.layers]

    @torch.no_grad()
    def rot(k, delta):
        if delta == 0:
            return k
        n = k.shape[2]
        pos = torch.full((1, n), delta, device=k.device, dtype=torch.long)
        cos, sin = rot_emb(k.float(), pos)
        cos, sin = cos[:, None].float(), sin[:, None].float()
        kf = k.float()
        return (kf * cos + rotate_half(kf) * sin).to(k.dtype)

    @torch.no_grad()
    def score(kv, suffix, pos):
        # suffix = question tokens + answer tokens; returns (sum logprob of answer, all-greedy-correct)
        c = DynamicCache()
        for li, (k, v) in enumerate(kv):
            c.update(k, v, li)
        ids = suffix + ANS[:-1]
        x = torch.tensor([ids], device=DEV)
        p = torch.arange(pos, pos + len(ids), device=DEV)[None]
        o = model(x, past_key_values=c, use_cache=True, position_ids=p, logits_to_keep=len(ANS))
        lp = torch.log_softmax(o.logits[0].float(), -1)
        a = torch.tensor(ANS, device=DEV)
        return lp[torch.arange(len(ANS)), a].sum().item(), int((lp.argmax(-1) == a).all().item())

    res = {}
    ANS = []
    NEAR = {}
    t0 = time.time()
    for kind in os.environ.get("KINDS", "near,dist").split(","):
        for L in LENS:
            rows = []
            for i, s in enumerate(samples):
                lg, sh = build(s, kind, L), build(s, kind, 0)
                bl, bs = lg["b0"], sh["b0"]
                if lg["ids"][bl:] != sh["ids"][bs:] or lg["ids"][:lg["f0"]] != sh["ids"][:sh["f0"]] or sh["f0"] != bs:
                    log("align-skip", kind, L, i); continue
                D = bl - bs
                sl, ss = lg["s0"], sh["s0"]
                suffix = lg["ids"][sl:]; ANS[:] = lg["ans"]
                al = build(s, kind, L, alt=1); ba = al["b0"]
                if al["ids"][ba:] != lg["ids"][bl:]:
                    log("alt-align-skip", i); continue
                try:
                    KL = prefill(lg["ids"], sl)
                except torch.cuda.OutOfMemoryError as e:
                    torch.cuda.empty_cache(); log("OOM", L, str(e)[:300]); break
                KS = prefill(sh["ids"], ss)
                KA = prefill(al["ids"], al["s0"])
                tl = [t - bl for t in lg["tgt"]]  # target positions relative to block start
                V = {}

                def W(kv_l, kv_s, keys=True, vals=True, layers=None, only=None, src_b=None):
                    sb = bs if src_b is None else src_b
                    dd = bl - sb
                    out = []
                    for li, ((k, v), (ks, vs)) in enumerate(zip(kv_l, kv_s)):
                        if layers is not None and li not in layers:
                            out.append((k, v)); continue
                        k2, v2 = k.clone(), v.clone()
                        idx = list(range(sl - bl)) if only is None else only
                        idx_t = torch.tensor(idx, device=k.device)
                        if keys:
                            k2[:, :, bl + idx_t] = rot(ks[:, :, sb + idx_t], dd)
                        if vals:
                            v2[:, :, bl + idx_t] = vs[:, :, sb + idx_t]
                        out.append((k2, v2))
                    return out

                def R(kv_l, shift=True):
                    out = []
                    for k, v in kv_l:
                        kb = rot(k[:, :, bl:sl], -D) if shift else k[:, :, bl:sl]
                        out.append((torch.cat([k[:, :, :bs], kb], 2), torch.cat([v[:, :, :bs], v[:, :, bl:sl]], 2)))
                    return out

                V["long"] = score(KL, suffix, sl)
                V["short"] = score(KS, suffix, ss)
                V["short_shift"] = score([(rot(k, D), v) for k, v in KS], suffix, ss + D)  # sanity: == short
                V["W"] = score(W(KL, KS), suffix, sl)
                V["W_K"] = score(W(KL, KS, vals=False), suffix, sl)
                V["W_V"] = score(W(KL, KS, keys=False), suffix, sl)
                V["W_tgt"] = score(W(KL, KS, only=tl), suffix, sl)
                for q in [1, 2, 3]:
                    V[f"W_lt{q}/4"] = score(W(KL, KS, layers=set(range(q * NL // 4))), suffix, sl)
                V["R"] = score(R(KL), suffix, ss)
                V["R_gap"] = score(R(KL, shift=False), suffix, sl)
                V["RW"] = score(R(W(KL, KS)), suffix, ss)  # sanity: == short
                # controls: transplant from a DIFFERENT long context (different filler, same length)
                V["A"] = score(W(KL, KA, src_b=ba), suffix, sl)
                V["A_K"] = score(W(KL, KA, vals=False, src_b=ba), suffix, sl)
                V["A_V"] = score(W(KL, KA, keys=False, src_b=ba), suffix, sl)
                V["A_lt3/4"] = score(W(KL, KA, layers=set(range(3 * NL // 4)), src_b=ba), suffix, sl)
                row = {k: dict(lp=v[0], c=v[1]) for k, v in V.items()}
                rows.append(row)
                del KL, KS, KA, V
            if not rows:
                continue
            agg = {k: dict(lp=float(np.mean([r[k]["lp"] for r in rows])), acc=float(np.mean([r[k]["c"] for r in rows])))
                   for k in rows[0]}
            gap = agg["short"]["lp"] - agg["long"]["lp"]
            frac = {k: (agg[k]["lp"] - agg["long"]["lp"]) / gap if abs(gap) > 1e-6 else float("nan") for k in agg}
            res.setdefault(kind, {})[L] = dict(n=len(rows), agg=agg, recovery=frac, rows=rows)
            log(f"[{kind} L={L} n={len(rows)} t={time.time()-t0:.0f}s] gap={gap:.3f}nats  " +
                "  ".join(f"{k}:acc={agg[k]['acc']:.2f},lp={agg[k]['lp']:.3f}" for k in agg))
            torch.cuda.empty_cache() if not TEST else None
    del model; torch.cuda.empty_cache() if not TEST else None
    return res


ALL = {}
for m in MODELS:
    try:
        ALL[m] = run_model(m)
    except Exception as e:
        import traceback; log("FAILED", m, repr(e)); log(traceback.format_exc())
    json.dump(ALL, open(os.path.join(OUT, "decomp.json"), "w"))
log("DONE")
