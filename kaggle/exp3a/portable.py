# Exp3: Do KV caches carry a "preceding-length signature"? Length-mismatch curve + recomputation-free correction.
import os, json, math, random, time
import numpy as np
import torch

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
TEST = bool(os.environ.get("TEST"))
DEV = "cpu" if TEST else "cuda:0"
OUT = os.environ.get("OUT", "/kaggle/working")
N_CAL = int(os.environ.get("N_CAL", "16"))
N_EVAL = int(os.environ.get("N_EVAL", "32"))
TARGETS = [int(x) for x in os.environ.get("TARGETS", "8000,30000").split(",")]
SOURCES = [int(x) for x in os.environ.get("SOURCES", "0,500,2000,8000,16000").split(",")]
KINDS = os.environ.get("KINDS", "near,text").split(",")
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

    def build(s, kind, L, alt=0):
        rng = random.Random(s["seed"] * 7 + L + 99991 * alt + hash(kind) % 1000)
        f = filler(kind, L, rng, s)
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

    res = {}
    t0 = time.time()
    for kind in KINDS:
        for LT in TARGETS:
            srcs = [x for x in SOURCES if x < LT]
            # ---- calibration: per-(layer) mean shift + diagonal affine map from source-block KV -> target-block KV ----
            acc_stats = {Ls: None for Ls in srcs}
            for i in range(N_CAL):
                s = samples[i]
                lg = build(s, kind, LT)
                KLb = block_kv(prefill(lg["ids"], lg["s0"]), lg["b0"], lg["s0"])
                for Ls in srcs:
                    sr = build(s, kind, Ls, alt=1)
                    if sr["ids"][sr["b0"]:] != lg["ids"][lg["b0"]:]:
                        continue
                    KSb = block_kv(prefill(sr["ids"], sr["s0"]), sr["b0"], sr["s0"])
                    if acc_stats[Ls] is None:
                        acc_stats[Ls] = [dict(n=0, sx=[0, 0], sy=[0, 0], sxx=[0, 0], sxy=[0, 0]) for _ in range(NL)]
                    for li in range(NL):
                        st = acc_stats[Ls][li]
                        for j in range(2):  # 0=K, 1=V ; x=source, y=target; stats per (head, dim) over tokens
                            x = KSb[li][j][0]; y = KLb[li][j][0]  # [h, n, d]
                            st["sx"][j] = st["sx"][j] + x.sum(1); st["sy"][j] = st["sy"][j] + y.sum(1)
                            st["sxx"][j] = st["sxx"][j] + (x * x).sum(1); st["sxy"][j] = st["sxy"][j] + (x * y).sum(1)
                        st["n"] += x.shape[1]
                torch.cuda.empty_cache() if not TEST else None
            corr = {}
            for Ls, stl in acc_stats.items():
                if stl is None:
                    continue
                corr[Ls] = []
                for st in stl:
                    n = st["n"]; layer = []
                    for j in range(2):
                        mx, my = st["sx"][j] / n, st["sy"][j] / n
                        vx = st["sxx"][j] / n - mx * mx; cxy = st["sxy"][j] / n - mx * my
                        a = (cxy / (vx + 1e-6)).clamp(-4, 4)
                        layer.append(dict(shift=(my - mx)[None, :, None, :], a=a[None, :, None, :], b=(my - a * mx)[None, :, None, :]))
                    corr[Ls].append(layer)
            log(f"[cal] {kind} LT={LT} done t={time.time()-t0:.0f}s")

            # ---- evaluation ----
            rows = []
            geo = {Ls: np.zeros((NL, 4)) for Ls in srcs}  # cosK, normratioK, cosV, normratioV
            for i in range(N_CAL, N_CAL + N_EVAL):
                s = samples[i]
                lg = build(s, kind, LT)
                bl, sl = lg["b0"], lg["s0"]; suffix = lg["ids"][sl:]; ans = lg["ans"]
                KL = prefill(lg["ids"], sl)
                orig = [(k[:, :, bl:sl].clone(), v[:, :, bl:sl].clone()) for k, v in KL]
                posL = torch.arange(bl, sl)
                row = {"long": score(KL, suffix, sl, ans)}
                tg = torch.tensor(lg["tgt"])
                for li, (kp, vp) in enumerate(block_kv(KL, bl, sl)):  # sanity: unrotate->rerotate round trip == long
                    KL[li][0][:, :, bl:sl] = rot(kp, posL).to(KL[li][0].dtype); KL[li][1][:, :, bl:sl] = vp.to(KL[li][1].dtype)
                row["selfcheck"] = score(KL, suffix, sl, ans)
                for li, (k, v) in enumerate(KL):
                    k[:, :, bl:sl] = orig[li][0]; v[:, :, bl:sl] = orig[li][1]
                for Ls in srcs:
                    sr = build(s, kind, Ls, alt=1)
                    if sr["ids"][sr["b0"]:] != lg["ids"][bl:]:
                        continue
                    KSb = block_kv(prefill(sr["ids"], sr["s0"]), sr["b0"], sr["s0"])
                    KLb = block_kv(KL, bl, sl)
                    for li in range(NL):
                        for j, off in [(0, 0), (1, 2)]:
                            x, y = KSb[li][j], KLb[li][j]
                            geo[Ls][li, off] += torch.nn.functional.cosine_similarity(x, y, dim=-1).mean().item() / N_EVAL
                            geo[Ls][li, off + 1] += (x.norm(dim=-1) / y.norm(dim=-1)).mean().item() / N_EVAL
                    for mode in ["raw", "shift", "affine"]:
                        if mode != "raw" and Ls not in corr:
                            continue
                        for scope in ["block", "tgt"]:
                            idx = torch.arange(sl - bl) if scope == "block" else tg
                            for li, (k, v) in enumerate(KL):
                                kp, vp = KSb[li]
                                if mode == "shift":
                                    kp = kp + corr[Ls][li][0]["shift"]; vp = vp + corr[Ls][li][1]["shift"]
                                elif mode == "affine":
                                    kp = kp * corr[Ls][li][0]["a"] + corr[Ls][li][0]["b"]
                                    vp = vp * corr[Ls][li][1]["a"] + corr[Ls][li][1]["b"]
                                kr = rot(kp, posL).to(k.dtype)
                                k[:, :, bl + idx] = kr[:, :, idx]; v[:, :, bl + idx] = vp[:, :, idx].to(v.dtype)
                            row[f"{mode}_{scope}_S{Ls}"] = score(KL, suffix, sl, ans)
                            for li, (k, v) in enumerate(KL):  # restore
                                k[:, :, bl:sl] = orig[li][0]; v[:, :, bl:sl] = orig[li][1]
                rows.append(row)
                del KL, orig
                torch.cuda.empty_cache() if not TEST else None
            keys = rows[0].keys()
            agg = {k: dict(acc=float(np.mean([r[k][1] for r in rows if k in r])), lp=float(np.mean([r[k][0] for r in rows if k in r])),
                           n=sum(k in r for r in rows)) for k in keys}
            res.setdefault(kind, {})[LT] = dict(agg=agg, geo={Ls: g.tolist() for Ls, g in geo.items()})
            log(f"[{kind} LT={LT} t={time.time()-t0:.0f}s] long acc={agg['long']['acc']:.2f} lp={agg['long']['lp']:.3f} selfcheck lp={agg['selfcheck']['lp']:.3f}")
            for Ls in srcs:
                line = "  ".join(f"{m}_{sc}:{agg[f'{m}_{sc}_S{Ls}']['acc']:.2f}/{agg[f'{m}_{sc}_S{Ls}']['lp']:.2f}"
                                 for m in ["raw", "shift", "affine"] for sc in ["block", "tgt"] if f"{m}_{sc}_S{Ls}" in agg)
                g = geo[Ls]
                log(f"   S={Ls:6d} {line}   cosK(early/late)={g[:NL//4,0].mean():.3f}/{g[-NL//4:,0].mean():.3f} "
                    f"cosV={g[:NL//4,2].mean():.3f}/{g[-NL//4:,2].mean():.3f} normK={g[-NL//4:,1].mean():.3f} normV={g[-NL//4:,3].mean():.3f}")
    del model; torch.cuda.empty_cache() if not TEST else None
    return res


ALL = {}
for m in MODELS:
    try:
        ALL[m] = run_model(m)
    except Exception as e:
        import traceback; log("FAILED", m, repr(e)); log(traceback.format_exc())
    json.dump(ALL, open(os.path.join(OUT, "portable.json"), "w"))
log("DONE")
