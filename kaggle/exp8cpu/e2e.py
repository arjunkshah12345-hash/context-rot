# Exp8d: END-TO-END query-agnostic KV-chunk caching with larger chunks (K_CHUNK=40) and controlled
# look-alikes (NLOOK=4 in near; none in clean). Methods: ISO/SHARED/CONTRAST/RAND_CHUNK + TRUE_CHUNK
# sanity (prefix = true preceding body). No per-entity methods in the default set.
import os, json, random, time
import numpy as np
import torch

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
TEST = bool(os.environ.get("TEST"))
DEV = os.environ.get("DEV", "cpu" if TEST else "cuda:0")
CUDA = DEV.startswith("cuda")
SHARD = int(os.environ.get("SHARD", "0")); NSHARD = int(os.environ.get("NSHARD", "1"))
if not CUDA: torch.set_num_threads(os.cpu_count())
OUT = os.environ.get("OUT", "/kaggle/working")
N_CAL = int(os.environ.get("N_CAL", "16"))
N_EVAL = int(os.environ.get("N_EVAL", "48"))
N_CLEAN = int(os.environ.get("N_CLEAN", "32"))
L_CTX = int(os.environ.get("L", "8000"))
P_CHUNK = int(os.environ.get("P_CHUNK", "1000"))
NLOOK = int(os.environ.get("NLOOK", "4"))
BTOK = int(os.environ.get("BTOK", "24000"))  # tokens per encode batch
MODELS = os.environ.get("MODELS", "Qwen/Qwen2.5-1.5B-Instruct").split(",")
METHODS = os.environ.get("METHODS", "ISO_CHUNK,SHARED_CHUNK,CONTRAST_CHUNK,RAND_CHUNK").split(",")
TRUE_CHUNK_MAX = int(os.environ.get("TRUE_CHUNK_MAX", "16"))  # near samples only
CH = 1024
K_CHUNK = 40
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "log.txt"), "a")


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


if not TEST and CUDA:
    os.system("pip install -q transformers==5.2.0 datasets accelerate 2>&1 | tail -2")
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
from transformers.cache_utils import DynamicCache

CITIES = sorted(set("""Paris Tokyo London Berlin Madrid Rome Moscow Cairo Sydney Toronto Chicago Boston Dublin Vienna Prague Warsaw Athens Lisbon Oslo Stockholm Helsinki Seoul Beijing Shanghai Mumbai Delhi Bangkok Jakarta Manila Lima Bogota Denver Seattle Houston Dallas Miami Atlanta Phoenix Austin Detroit Montreal Vancouver Melbourne Auckland Nairobi Lagos Istanbul Dubai Tehran Baghdad Havana Brussels Amsterdam Geneva Zurich Munich Hamburg Milan Venice Florence Naples Barcelona Seville Valencia Kyoto Osaka Singapore Oxford Cambridge Glasgow Edinburgh Liverpool Manchester""".split()))
# corpus ("directory") names
FIRST = "Aria Bram Cleo Dax Elio Faye Gus Hana Ivo Jun Kian Lena Milo Nia Otto Pia Quin Rhea Saul Tara Uma Vik Wren Xena Yuri Zane Abel Bea Cyrus Dina Ezra Flor Gia Hugo Iris Joel Kai Lior Mae Nico".split()
LAST = "Ashby Brandt Corvin Dorsey Elling Fenwick Garza Holt Ingram Jarvis Kessler Lowry Marsh Nolan Okafor Pryce Quill Rourke Sato Thorne Ulrich Vance Whitlock Xu Yates Zeller Abbott Bishop Crane Doyle".split()
# disjoint pool used ONLY to synthesize look-alikes / unrelated names at encode time
GFIRST = "Ada Ben Cara Dev Emi Finn Gwen Hal Ines Jay Kira Leo Mira Ned Ola Pax Rosa Sam Tess Vera Wade Yara Zoe Alma Boris Cora Dante Elsa Felix Greta".split()
GLAST = "Adler Barlow Chen Dunn Ellis Frost Gale Hart Irwin Joyce Keane Lyle Moss Nash Oakes Penn Reid Shaw Tate Voss Webb York Zane_ Amos Blake Cole Drake Eaton Ford Grant".split()
GLAST = [x for x in GLAST if not x.endswith("_")]
assert not (set(GFIRST) & set(FIRST)) and not (set(GLAST) & set(LAST))
TPL = ["- {n} lives in {c}.", "- {n} moved to {c} a few years ago.", "- {n}'s home address is in {c}.",
       "- {n} works and lives in {c}."]
YEARS = None
if TEST:
    WIKI = "The quick brown fox jumps over the lazy dog near the old river bank. " * 3000
else:
    from datasets import load_dataset
    w = load_dataset("Salesforce/wikitext", "wikitext-103-raw-v1", split="train[:5%]")
    WIKI = " ".join(t.strip() for t in w["text"] if len(t.strip()) > 200)[:400_000]


def rotate_half(x):
    return torch.cat((-x[..., x.shape[-1] // 2:], x[..., : x.shape[-1] // 2]), dim=-1)


def run_model(MODEL):
    tok = AutoTokenizer.from_pretrained(MODEL)
    if TEST:
        c = AutoConfig.from_pretrained(MODEL); c.num_hidden_layers = 3; c.hidden_size = 128
        c.intermediate_size = 256; c.num_attention_heads = 4; c.num_key_value_heads = 2; c.head_dim = 32
        model = AutoModelForCausalLM.from_config(c).to(DEV).eval()
    else:
        model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float16 if CUDA else torch.float32, device_map=DEV,
                                                     attn_implementation="sdpa").eval()
    NL = model.config.num_hidden_layers
    rot_emb = model.model.rotary_emb
    PAD = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    E = lambda s: tok.encode(s, add_special_tokens=False)
    ctok = {c: E(" " + c) for c in CITIES}
    tmpl = tok.apply_chat_template([{"role": "user", "content": "@@@"}], tokenize=False, add_generation_prompt=True)
    HEAD_S, TAIL_S = tmpl.split("@@@")
    HEAD = E(HEAD_S); H = len(HEAD)
    wid = E(WIKI); SHARED = wid[1000:1000 + P_CHUNK]
    log(f"=== {MODEL} layers={NL} H={H}")

    def lines_until(ntok, rng, mk):
        out, cur = [], 0
        while cur < ntok:
            ln = rng.choice(TPL).format(n=mk(), c=rng.choice(CITIES)) + "\n"
            out.append(ln); cur += len(E(ln))
        return E("Earlier records:\n" + "".join(out))[:ntok]

    def lookalikes(names, ntok, rng):  # competitors that share first OR last name with one of `names`
        def mk():
            f, l = rng.choice(names).split()
            return f"{f} {rng.choice(GLAST)}" if rng.random() < 0.5 else f"{rng.choice(GFIRST)} {l}"
        return lines_until(ntok, rng, mk)

    def unrelated(ntok, rng):
        return lines_until(ntok, rng, lambda: f"{rng.choice(GFIRST)} {rng.choice(GLAST)}")

    def make_sample(seed, clean):
        rng = random.Random(seed)
        tf, tl = rng.choice(FIRST), rng.choice(LAST); target = f"{tf} {tl}"
        # Both conditions: filler excludes any name sharing target's first or last name
        pool = [f"{f} {l}" for f in FIRST for l in LAST if f"{f} {l}" != target and not (f == tf or l == tl)]
        rng.shuffle(pool)
        chunks, ntok, pi = [], 0, 0
        while ntok < L_CTX:
            ents = [(pool[pi + j], rng.choice(CITIES), rng.choice(TPL)) for j in range(K_CHUNK)]; pi += K_CHUNK
            chunks.append(ents); ntok += 12 * K_CHUNK
        ci = rng.randrange(len(chunks) // 5, len(chunks) * 4 // 5); ji = rng.randrange(K_CHUNK)
        tcity = rng.choice(CITIES)
        chunks[ci][ji] = (target, tcity, chunks[ci][ji][2])
        nlook = 0
        if not clean:
            # Exactly NLOOK look-alikes: half share first name, half share last; cities != target city
            assert NLOOK % 2 == 0 and NLOOK >= 2
            cities_alt = [c for c in CITIES if c != tcity]
            lasts_alt = [l for l in LAST if l != tl]
            firsts_alt = [f for f in FIRST if f != tf]
            la_ents = []
            for _ in range(NLOOK // 2):
                la_ents.append((f"{tf} {rng.choice(lasts_alt)}", rng.choice(cities_alt), rng.choice(TPL)))
            for _ in range(NLOOK // 2):
                la_ents.append((f"{rng.choice(firsts_alt)} {tl}", rng.choice(cities_alt), rng.choice(TPL)))
            rng.shuffle(la_ents)
            slots = [(k, j) for k in range(len(chunks)) for j in range(K_CHUNK) if not (k == ci and j == ji)]
            same = [s for s in slots if s[0] == ci]
            other = [s for s in slots if s[0] != ci]
            rng.shuffle(same); rng.shuffle(other)
            # At least one look-alike in the target's chunk
            chosen = [same[0]] + (same[1:] + other)[: NLOOK - 1]
            for (k, j), ent in zip(chosen, la_ents):
                chunks[k][j] = ent
            nlook = NLOOK
        # token pieces
        segs = []  # (kind, chunk idx, entity names, ids)
        for k, ents in enumerate(chunks):
            segs.append(("hdr", k, [], E("\nRecords:\n")))
            for n, c, t in ents:
                segs.append(("ent", k, [n], E(t.format(n=n, c=c) + "\n")))
        body = [i for s in segs for i in s[3]]
        q = E(f"\nQuestion: Which city does {target} live in? Answer with just the city name." + TAIL_S + "City:")
        return dict(chunks=chunks, segs=segs, body=body, q=q, ans=ctok[tcity], seed=seed, nlook=nlook)

    @torch.no_grad()
    def rot(k, pos):  # k [h,n,d] -> rotate by positions pos [n]
        cos, sin = rot_emb(k[None].float(), pos.to(k.device).long()[None])
        return (k.float() * cos[0][None] + rotate_half(k.float()) * sin[0][None])

    @torch.no_grad()
    def full_pre(ids):  # FULL prefill of head+body; return pre-RoPE body K, V per layer [h,n,d] fp32
        c = DynamicCache(); n = len(ids)
        for a in range(0, n, CH):
            b = min(n, a + CH)
            model(torch.tensor([ids[a:b]], device=DEV), past_key_values=c, use_cache=True, logits_to_keep=1,
                  position_ids=torch.arange(a, b, device=DEV)[None])
        pos = torch.arange(H, n, device=DEV)
        head = [(l.keys[:, :, :H].clone(), l.values[:, :, :H].clone()) for l in c.layers]
        body = [(rot(l.keys[0, :, H:], -pos), l.values[0, :, H:].float()) for l in c.layers]
        return head, body

    @torch.no_grad()
    def encode(items, nbody):  # items: (prefix_ids, seg_ids, body_offset). Returns pre-RoPE body K,V
        Kb = [None] * NL; Vb = [None] * NL
        order = sorted(range(len(items)), key=lambda i: len(items[i][0]) + len(items[i][1]))
        i = 0
        while i < len(order):
            T = H + len(items[order[i]][0]) + len(items[order[i]][1])
            j = i
            while j < len(order) and (j - i + 1) * (H + len(items[order[j]][0]) + len(items[order[j]][1])) <= BTOK:
                j += 1
            j = max(j, i + 1); batch = order[i:j]
            T = max(H + len(items[b][0]) + len(items[b][1]) for b in batch)
            ids = torch.full((len(batch), T), PAD, dtype=torch.long); mask = torch.zeros((len(batch), T), dtype=torch.long)
            pos = torch.zeros((len(batch), T), dtype=torch.long); meta = []
            for r, b in enumerate(batch):
                pre, seg, off = items[b]; seq = HEAD + pre + seg; lp = T - len(seq)
                ids[r, lp:] = torch.tensor(seq); mask[r, lp:] = 1; pos[r, lp:] = torch.arange(len(seq))
                meta.append((lp + H + len(pre), H + len(pre), len(seg), off))
            c = DynamicCache()
            model(ids.to(DEV), attention_mask=mask.to(DEV), position_ids=pos.to(DEV), past_key_values=c,
                  use_cache=True, logits_to_keep=1)
            for li, l in enumerate(c.layers):
                if Kb[li] is None:
                    Kb[li] = torch.zeros((l.keys.shape[1], nbody, l.keys.shape[3]), device=DEV)
                    Vb[li] = torch.zeros((l.values.shape[1], nbody, l.values.shape[3]), device=DEV)
                for r, (col, sp, n, off) in enumerate(meta):
                    Kb[li][:, off:off + n] = rot(l.keys[r, :, col:col + n], -torch.arange(sp, sp + n, device=DEV))
                    Vb[li][:, off:off + n] = l.values[r, :, col:col + n].float()
            del c
            i = j
        return list(zip(Kb, Vb))

    def items_for(method, s):
        rng = random.Random(s["seed"] * 31 + sum(map(ord, method)))
        items, off = [], 0
        if method.endswith("_CHUNK"):
            cur = None
            for kind, k, names, ids in s["segs"]:
                if kind == "hdr":
                    if cur: items.append(cur)
                    if method == "ISO_CHUNK":
                        pre = []
                    elif method == "SHARED_CHUNK":
                        pre = SHARED
                    elif method == "RAND_CHUNK":
                        pre = unrelated(P_CHUNK, rng)
                    elif method == "TRUE_CHUNK":
                        pre = s["body"][:off]
                    else:  # CONTRAST_CHUNK
                        pre = lookalikes([n for n, _, _ in s["chunks"][k]], P_CHUNK, rng)
                    cur = [pre, [], off]
                cur[1] = cur[1] + ids; off += len(ids)
            items.append(cur)
        else:
            raise ValueError(f"unknown / removed method: {method}")
        return [tuple(x) for x in items]

    @torch.no_grad()
    def score(head, body, shift, s):
        n = len(s["body"]); pos = torch.arange(H, H + n, device=DEV)
        c = DynamicCache()
        for li in range(NL):
            k, v = body[li]
            if shift is not None:
                k = k + shift[li][0][:, None]; v = v + shift[li][1][:, None]
            K = torch.cat([head[li][0], rot(k, pos)[None].to(head[li][0].dtype)], 2)
            V = torch.cat([head[li][1], v[None].to(head[li][1].dtype)], 2)
            c.update(K, V, li)
        ids = s["q"] + s["ans"][:-1]; P = H + n
        o = model(torch.tensor([ids], device=DEV), past_key_values=c, use_cache=True,
                  position_ids=torch.arange(P, P + len(ids), device=DEV)[None], logits_to_keep=len(s["ans"]))
        lp = torch.log_softmax(o.logits[0].float(), -1); a = torch.tensor(s["ans"], device=DEV)
        return lp[torch.arange(len(a)), a].sum().item(), int((lp.argmax(-1) == a).all().item())

    # ---- self-check: encoding a segment after the true preceding body (left-padded in a batch) == FULL
    sc = make_sample(77, clean=False); n = len(sc["body"]); _, fb = full_pre(HEAD + sc["body"])
    offs = []; o = 0
    for seg in sc["segs"]:
        offs.append(o); o += len(seg[3])
    pick = [len(sc["segs"]) - 1, len(sc["segs"]) // 3, 5]
    its = [(sc["body"][:offs[p]], sc["segs"][p][3], offs[p]) for p in pick]
    eb = encode(its, n)
    for p in pick[1:]:  # also single-item (no padding) encodes
        e1 = encode([(sc["body"][:offs[p]], sc["segs"][p][3], offs[p])], n); a_, b_ = offs[p], offs[p] + len(sc["segs"][p][3])
        log(f"[selfcheck-nopad seg {p}] K={max((e1[li][0][:, a_:b_] - fb[li][0][:, a_:b_]).abs().max().item() for li in range(NL)):.2e} Kref={fb[0][0][:, a_:b_].abs().max().item():.2e}")
    for p in pick:
        a_, b_ = offs[p], offs[p] + len(sc["segs"][p][3])
        dk = max((eb[li][0][:, a_:b_] - fb[li][0][:, a_:b_]).abs().max().item() / (fb[li][0][:, a_:b_].abs().max().item() + 1e-6) for li in range(NL))
        dv = max((eb[li][1][:, a_:b_] - fb[li][1][:, a_:b_]).abs().max().item() / (fb[li][1][:, a_:b_].abs().max().item() + 1e-6) for li in range(NL))
        log(f"[selfcheck seg {p} off {a_}] rel max err K={dk:.4f} V={dv:.4f}")
    del fb, eb

    t0 = time.time()
    # ---- calibration (near corpus only): per-method mean pre-RoPE (FULL - method) shift per layer/head/dim
    SUM = {m: None for m in METHODS}; NT = 0
    for i in range(N_CAL):
        s = make_sample(1000 + i, clean=False)
        _, fb = full_pre(HEAD + s["body"]); n = len(s["body"]); NT += n
        for m in METHODS:
            mb = encode(items_for(m, s), n)
            d = [((fb[li][0] - mb[li][0]).sum(1), (fb[li][1] - mb[li][1]).sum(1)) for li in range(NL)]
            SUM[m] = d if SUM[m] is None else [(a[0] + b[0], a[1] + b[1]) for a, b in zip(SUM[m], d)]
            del mb
        del fb
        if CUDA: torch.cuda.empty_cache()
        log(f"[cal {i}] n={n} t={time.time()-t0:.0f}s")
    SHIFT = {m: [(a / NT, b / NT) for a, b in SUM[m]] for m in METHODS}

    res = {}
    for ctx, nev, base in [("near", N_EVAL, 5000), ("clean", N_CLEAN, 9000)]:
        rows = []
        for i in range(SHARD, nev, NSHARD):
            s = make_sample(base + i, clean=(ctx == "clean"))
            head, fb = full_pre(HEAD + s["body"]); n = len(s["body"])
            row = {"FULL": score(head, fb, None, s), "nlook": s["nlook"], "n": n}
            del fb
            for m in METHODS:
                mb = encode(items_for(m, s), n)
                row[m + "_raw"] = score(head, mb, None, s)
                row[m + "_shift"] = score(head, mb, SHIFT[m], s)
                del mb
            # TRUE_CHUNK sanity: costly; only first TRUE_CHUNK_MAX near samples
            if ctx == "near" and i < TRUE_CHUNK_MAX:
                mb = encode(items_for("TRUE_CHUNK", s), n)
                row["TRUE_CHUNK_raw"] = score(head, mb, None, s)
                del mb
            rows.append(row)
            if CUDA: torch.cuda.empty_cache()
            if i % 8 == 0:
                log(f"[{ctx} {i}] t={time.time()-t0:.0f}s nlook={s['nlook']} " +
                    " ".join(f"{k}:{v[1]}" for k, v in row.items() if isinstance(v, tuple)))
        # Aggregate; TRUE_CHUNK may be present on a subset of rows
        key_order = []
        for r in rows:
            for k, v in r.items():
                if isinstance(v, tuple) and k not in key_order:
                    key_order.append(k)
        agg = {}
        for k in key_order:
            subset = [r[k] for r in rows if k in r and isinstance(r[k], tuple)]
            agg[k] = dict(acc=float(np.mean([x[1] for x in subset])),
                          lp=float(np.mean([x[0] for x in subset])), n=len(subset))
        res[ctx] = dict(agg=agg, rows=rows)
        log(f"--- {MODEL} {ctx} L={L_CTX} n={len(rows)} mean_lookalikes={np.mean([r['nlook'] for r in rows]):.1f}")
        for k in key_order:
            log(f"   {k:20s} acc={agg[k]['acc']:.2f} lp={agg[k]['lp']:.2f}")
    del model
    if CUDA: torch.cuda.empty_cache()
    return res


ALL = {}
for m in MODELS:
    try:
        ALL[m] = run_model(m)
    except Exception as e:
        import traceback; log("FAILED", m, repr(e)); log(traceback.format_exc())
    json.dump(ALL, open(os.path.join(OUT, "e2e.json"), "w"))
log("DONE")
