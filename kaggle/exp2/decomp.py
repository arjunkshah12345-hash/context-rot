# Exp2: causal write-vs-read decomposition of context rot via RoPE-corrected KV transplants.
import os, json, math, random, time
import numpy as np
import torch

TEST = bool(os.environ.get("TEST"))
DEV = "cpu" if TEST else "cuda:0"
OUT = os.environ.get("OUT", "/kaggle/working")
N = int(os.environ.get("N", "48"))
LENS = [int(x) for x in os.environ.get("LENS", "4000,16000,30000").split(",")]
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
    cities = sorted({c for c in CITIES_ALL if len(tok.encode(" " + c, add_special_tokens=False)) == 1})
    ctok = {c: tok.encode(" " + c, add_special_tokens=False)[0] for c in cities}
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
        while cur < ntok:
            ln = f"- {rand_name(rng, excl)} lives in {rng.choice(cities)}."
            lines.append(ln); cur += len(tok.encode(ln + "\n", add_special_tokens=False))
        return "Earlier records:\n" + "\n".join(lines)

    def build(s, kind, L):
        rng = random.Random(s["seed"] * 7 + L + (0 if kind == "text" else 3))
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
        model(torch.tensor([ids[:n]], device=DEV), past_key_values=c, use_cache=True)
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
        c = DynamicCache()
        for li, (k, v) in enumerate(kv):
            c.update(k, v, li)
        x = torch.tensor([suffix], device=DEV)
        p = torch.arange(pos, pos + len(suffix), device=DEV)[None]
        o = model(x, past_key_values=c, use_cache=True, position_ids=p)
        return torch.log_softmax(o.logits[0, -1].float(), -1)

    res = {}
    t0 = time.time()
    for kind in ["dist", "text"]:
        for L in LENS:
            rows = []
            for i, s in enumerate(samples):
                lg, sh = build(s, kind, L), build(s, kind, 0)
                bl, bs = lg["b0"], sh["b0"]
                if lg["ids"][bl:] != sh["ids"][bs:] or lg["ids"][:lg["f0"]] != sh["ids"][:sh["f0"]] or sh["f0"] != bs:
                    log("align-skip", kind, L, i); continue
                D = bl - bs
                sl, ss = lg["s0"], sh["s0"]
                suffix = lg["ids"][sl:]; ans = lg["ans"]
                try:
                    KL = prefill(lg["ids"], sl)
                except torch.cuda.OutOfMemoryError:
                    torch.cuda.empty_cache(); log("OOM", L); break
                KS = prefill(sh["ids"], ss)
                tl = [t - bl for t in lg["tgt"]]  # target positions relative to block start
                V = {}

                def W(kv_l, kv_s, keys=True, vals=True, layers=None, only=None):
                    out = []
                    for li, ((k, v), (ks, vs)) in enumerate(zip(kv_l, kv_s)):
                        if layers is not None and li not in layers:
                            out.append((k, v)); continue
                        k2, v2 = k.clone(), v.clone()
                        idx = list(range(sl - bl)) if only is None else only
                        idx_t = torch.tensor(idx, device=k.device)
                        if keys:
                            k2[:, :, bl + idx_t] = rot(ks[:, :, bs + idx_t], D)
                        if vals:
                            v2[:, :, bl + idx_t] = vs[:, :, bs + idx_t]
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
                row = {k: dict(lp=v[ans].item(), c=int(v.argmax().item() == ans)) for k, v in V.items()}
                rows.append(row)
                del KL, KS, V
            if not rows:
                continue
            agg = {k: dict(lp=float(np.mean([r[k]["lp"] for r in rows])), acc=float(np.mean([r[k]["c"] for r in rows])))
                   for k in rows[0]}
            gap = agg["short"]["lp"] - agg["long"]["lp"]
            frac = {k: (agg[k]["lp"] - agg["long"]["lp"]) / gap if abs(gap) > 1e-6 else float("nan") for k in agg}
            res.setdefault(kind, {})[L] = dict(n=len(rows), agg=agg, recovery=frac, rows=rows)
            log(f"[{kind} L={L} n={len(rows)} t={time.time()-t0:.0f}s] gap={gap:.3f}nats  " +
                "  ".join(f"{k}:acc={agg[k]['acc']:.2f},rec={frac[k]:+.2f}" for k in agg))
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
