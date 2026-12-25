import os
os.environ.setdefault("DEV", "cuda:0")
os.environ.setdefault("BTOK", "9000")
os.environ.setdefault("FP32", "1")
import os
# exp12: mechanism of isolated-chunk damage. Is ISO's failure positional, length/attention-dilution, or entity-content?
#   ISO_POS  : chunk encoded alone but at its TRUE RoPE position (no prefix tokens)  -> position only
#   PADk     : k tokens of neutral filler prose (no entities) before each chunk       -> length, no entity content
#   RANDk    : k tokens of unrelated-name directory lines before each chunk           -> entity content (RAND1K = paper's RAND1K)
os.environ.setdefault("TASK", "directory")
os.environ.setdefault("MODELS", "Qwen/Qwen2.5-1.5B-Instruct")
os.environ.setdefault("METHODS", "ISO,ISO_POS,PAD1K,RAND250,RAND1K,RAND4K")
os.environ.setdefault("BUDGETS", "0.5")
os.environ.setdefault("TRUE_EVERY", "0")
os.environ.setdefault("DEV", "cpu")
os.environ.setdefault("N_CLEAN", "0")
# Exp11cpu: Generalization of query-agnostic KV-cache repair.
# Arm a (TASK=directory): cross-model replication on ibm-granite/granite-3.3-2b-instruct.
# Arm b (TASK=prose): natural-prose biography paragraphs on Qwen/Qwen2.5-1.5B-Instruct.
import os, json, random, time
from collections import Counter, defaultdict
import numpy as np
import torch

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
TEST = bool(os.environ.get("TEST"))
DEV = os.environ.get("DEV", "cpu" if TEST else "cuda:0")
CUDA = DEV.startswith("cuda")
SHARD = int(os.environ.get("SHARD", "0")); NSHARD = int(os.environ.get("NSHARD", "1"))
if not CUDA: torch.set_num_threads(os.cpu_count())
OUT = os.environ.get("OUT", "/kaggle/working")
TASK = os.environ.get("TASK", "directory")  # "directory" or "prose"
N_EVAL = int(os.environ.get("N_EVAL", "48"))
N_CLEAN = int(os.environ.get("N_CLEAN", "32"))
L_CTX = int(os.environ.get("L", "8000"))
P_CHUNK = int(os.environ.get("P_CHUNK", "1000"))
NLOOK = int(os.environ.get("NLOOK", "4"))
BTOK = int(os.environ.get("BTOK", "24000"))
TRUE_EVERY = int(os.environ.get("TRUE_EVERY", "1"))  # 0=skip, 1=all, k=when i%k==0
SKIP_SELFCHECK = int(os.environ.get("SKIP_SELFCHECK", "1" if SHARD > 0 else "0"))
MODELS = os.environ.get("MODELS", "Qwen/Qwen2.5-1.5B-Instruct").split(",")
METHODS = os.environ.get("METHODS", "ISO,RAND1K,KONLY,VONLY,SR_RAND,SR_BOUND,SR_CB").split(",")
BUDGETS = [float(x) for x in os.environ.get("BUDGETS", "0.5").split(",") if x.strip()]
CH = 1024
K_CHUNK = int(os.environ.get("K_CHUNK", "12" if TASK == "prose" else "40"))
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "log.txt"), "a")


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


if not TEST and CUDA:
    os.system("pip install -q transformers==5.2.0 datasets accelerate 2>&1 | tail -2")
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
from transformers.cache_utils import DynamicCache

CITIES = sorted(set("""Paris Tokyo London Berlin Madrid Rome Moscow Cairo Sydney Toronto Chicago Boston Dublin Vienna Prague Warsaw Athens Lisbon Oslo Stockholm Helsinki Seoul Beijing Shanghai Mumbai Delhi Bangkok Jakarta Manila Lima Bogota Denver Seattle Houston Dallas Miami Atlanta Phoenix Austin Detroit Montreal Vancouver Melbourne Auckland Nairobi Lagos Istanbul Dubai Tehran Baghdad Havana Brussels Amsterdam Geneva Zurich Munich Hamburg Milan Venice Florence Naples Barcelona Seville Valencia Kyoto Osaka Singapore Oxford Cambridge Glasgow Edinburgh Liverpool Manchester""".split()))
FIRST = "Aria Bram Cleo Dax Elio Faye Gus Hana Ivo Jun Kian Lena Milo Nia Otto Pia Quin Rhea Saul Tara Uma Vik Wren Xena Yuri Zane Abel Bea Cyrus Dina Ezra Flor Gia Hugo Iris Joel Kai Lior Mae Nico".split()
LAST = "Ashby Brandt Corvin Dorsey Elling Fenwick Garza Holt Ingram Jarvis Kessler Lowry Marsh Nolan Okafor Pryce Quill Rourke Sato Thorne Ulrich Vance Whitlock Xu Yates Zeller Abbott Bishop Crane Doyle".split()
GFIRST = "Ada Ben Cara Dev Emi Finn Gwen Hal Ines Jay Kira Leo Mira Ned Ola Pax Rosa Sam Tess Vera Wade Yara Zoe Alma Boris Cora Dante Elsa Felix Greta".split()
GLAST = "Adler Barlow Chen Dunn Ellis Frost Gale Hart Irwin Joyce Keane Lyle Moss Nash Oakes Penn Reid Shaw Tate Voss Webb York Zane_ Amos Blake Cole Drake Eaton Ford Grant".split()
GLAST = [x for x in GLAST if not x.endswith("_")]
assert not (set(GFIRST) & set(FIRST)) and not (set(GLAST) & set(LAST))
TPL = ["- {n} lives in {c}.", "- {n} moved to {c} a few years ago.", "- {n}'s home address is in {c}.",
       "- {n} works and lives in {c}."]
JOBS = ["architect", "biologist", "carpenter", "dentist", "economist", "florist", "geologist",
        "historian", "illustrator", "journalist", "librarian", "mechanic", "nurse", "optician",
        "pharmacist", "sculptor", "tailor", "violinist", "welder", "zoologist"]
HOBBIES = ["birdwatching", "chess", "cycling", "gardening", "hiking", "kayaking", "knitting",
           "origami", "painting", "photography", "pottery", "rowing", "sailing", "sketching",
           "swimming", "tennis", "woodworking", "baking", "calligraphy", "stargazing"]
PROSE_TPL = [
    "{n} works as a {job} and has lived in {c} for several years. In their free time, they enjoy {hobby}. Last autumn, {n} spent a week visiting {vc} for a conference.",
    "Based in {c}, {n} is a {job} who spends weekends {hobby}. Earlier this year, they traveled to {vc} to see old friends.",
    "{n} is a {job} whose home is in {c}. Outside of work, {n} is passionate about {hobby}, and they recently took a short trip to {vc}.",
    "After training as a {job}, {n} settled permanently in {c}. They love {hobby} and once visited {vc} during a summer vacation.",
]


def rotate_half(x):
    return torch.cat((-x[..., x.shape[-1] // 2:], x[..., : x.shape[-1] // 2]), dim=-1)


def expand_methods(methods, budgets):
    out = []
    for m in methods:
        if m.startswith("SR_"):
            for r in budgets:
                out.append(f"{m}@{r}")
        else:
            out.append(m)
    return out


def run_model(MODEL):
    tok = AutoTokenizer.from_pretrained(MODEL)
    if TEST:
        c = AutoConfig.from_pretrained(MODEL); c.num_hidden_layers = 3; c.hidden_size = 128
        c.intermediate_size = 256; c.num_attention_heads = 4; c.num_key_value_heads = 2; c.head_dim = 32
        model = AutoModelForCausalLM.from_config(c).to(DEV).eval()
    else:
        kw = dict(torch_dtype=torch.float16 if (CUDA and os.environ.get("FP32", "1") != "1") else torch.float32, attn_implementation="sdpa")
        if CUDA:
            kw["device_map"] = DEV
        model = AutoModelForCausalLM.from_pretrained(MODEL, **kw)
        if not CUDA:
            model = model.to(DEV)
        model = model.eval()
    NL = model.config.num_hidden_layers
    rot_emb = model.model.rotary_emb
    PAD = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    E = lambda s: tok.encode(s, add_special_tokens=False)
    ctok = {c: E(" " + c) for c in CITIES}
    tmpl = tok.apply_chat_template([{"role": "user", "content": "@@@"}], tokenize=False, add_generation_prompt=True)
    HEAD_S, TAIL_S = tmpl.split("@@@")
    HEAD = E(HEAD_S); H = len(HEAD)
    log(f"=== {MODEL} task={TASK} layers={NL} H={H} K_CHUNK={K_CHUNK} TRUE_EVERY={TRUE_EVERY}")
    METH = expand_methods(METHODS, BUDGETS)
    # Qwen2 accepts attention_mask dict; Granite and Llama accept a ready 4D float mask.
    USE_MASK_DICT = getattr(model.config, "model_type", "") == "qwen2"

    def fmt_ent(ent, rng):
        n, c, t = ent
        if TASK == "prose":
            vc = rng.choice([x for x in CITIES if x != c])
            return t.format(n=n, c=c, job=rng.choice(JOBS), hobby=rng.choice(HOBBIES), vc=vc) + "\n"
        return t.format(n=n, c=c) + "\n"

    def lines_until(ntok, rng, mk):
        out, cur = [], 0
        tpls = PROSE_TPL if TASK == "prose" else TPL
        hdr = "Earlier profiles:\n" if TASK == "prose" else "Earlier records:\n"
        while cur < ntok:
            c = rng.choice(CITIES)
            ln = fmt_ent((mk(), c, rng.choice(tpls)), rng)
            out.append(ln); cur += len(E(ln))
        return E(hdr + "".join(out))[:ntok]

    def unrelated(ntok, rng):
        return lines_until(ntok, rng, lambda: f"{rng.choice(GFIRST)} {rng.choice(GLAST)}")

    def name_token_span(line, name):
        i = line.index(name)
        a, b = len(E(line[:i])), len(E(line[: i + len(name)]))
        return a, b

    def make_sample(seed, clean):
        rng = random.Random(seed)
        tpls = PROSE_TPL if TASK == "prose" else TPL
        est_tok = 36 if TASK == "prose" else 12
        tf, tl = rng.choice(FIRST), rng.choice(LAST); target = f"{tf} {tl}"
        pool = [f"{f} {l}" for f in FIRST for l in LAST if f"{f} {l}" != target and not (f == tf or l == tl)]
        rng.shuffle(pool)
        chunks, ntok, pi = [], 0, 0
        while ntok < L_CTX:
            ents = [(pool[pi + j], rng.choice(CITIES), rng.choice(tpls)) for j in range(K_CHUNK)]; pi += K_CHUNK
            chunks.append(ents); ntok += est_tok * K_CHUNK
        ci = rng.randrange(len(chunks) // 5, len(chunks) * 4 // 5); ji = rng.randrange(K_CHUNK)
        tcity = rng.choice(CITIES)
        chunks[ci][ji] = (target, tcity, chunks[ci][ji][2])
        nlook = 0
        if not clean:
            assert NLOOK % 2 == 0 and NLOOK >= 2
            cities_alt = [c for c in CITIES if c != tcity]
            lasts_alt = [l for l in LAST if l != tl]
            firsts_alt = [f for f in FIRST if f != tf]
            la_ents = []
            for _ in range(NLOOK // 2):
                la_ents.append((f"{tf} {rng.choice(lasts_alt)}", rng.choice(cities_alt), rng.choice(tpls)))
            for _ in range(NLOOK // 2):
                la_ents.append((f"{rng.choice(firsts_alt)} {tl}", rng.choice(cities_alt), rng.choice(tpls)))
            rng.shuffle(la_ents)
            slots = [(k, j) for k in range(len(chunks)) for j in range(K_CHUNK) if not (k == ci and j == ji)]
            same = [s for s in slots if s[0] == ci]
            other = [s for s in slots if s[0] != ci]
            rng.shuffle(same); rng.shuffle(other)
            chosen = [same[0]] + (same[1:] + other)[: NLOOK - 1]
            for (k, j), ent in zip(chosen, la_ents):
                chunks[k][j] = ent
            nlook = NLOOK
        segs, name_spans = [], []
        off = 0
        hdr_s = "\nProfiles:\n" if TASK == "prose" else "\nRecords:\n"
        for k, ents in enumerate(chunks):
            ids = E(hdr_s); segs.append(("hdr", k, [], ids)); off += len(ids)
            for n, c, t in ents:
                line = fmt_ent((n, c, t), rng)
                ids = E(line)
                a, b = name_token_span(line, n)
                name_spans.append((off + a, off + b, n, k))
                segs.append(("ent", k, [n], ids)); off += len(ids)
        body = [i for s in segs for i in s[3]]
        q = E(f"\nQuestion: Which city does {target} live in? Answer with just the city name." + TAIL_S + "City:")
        return dict(chunks=chunks, segs=segs, body=body, q=q, ans=ctok[tcity], seed=seed, nlook=nlook,
                    name_spans=name_spans)

    @torch.no_grad()
    def rot(k, pos):
        cos, sin = rot_emb(k[None].float(), pos.to(k.device).long()[None])
        return (k.float() * cos[0][None] + rotate_half(k.float()) * sin[0][None])

    @torch.no_grad()
    def full_pre(ids):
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
    def encode(items, nbody):
        Kb = [None] * NL; Vb = [None] * NL
        order = sorted(range(len(items)), key=lambda i: len(items[i][0]) + len(items[i][1]))
        i = 0
        while i < len(order):
            j = i
            while j < len(order) and (j - i + 1) * (H + len(items[order[j]][0]) + len(items[order[j]][1])) <= BTOK:
                j += 1
            j = max(j, i + 1); batch = order[i:j]
            T = max(H + len(items[b][0]) + len(items[b][1]) for b in batch)
            ids = torch.full((len(batch), T), PAD, dtype=torch.long); mask = torch.zeros((len(batch), T), dtype=torch.long)
            pos = torch.zeros((len(batch), T), dtype=torch.long); meta = []
            for r, b in enumerate(batch):
                pre, seg, off = items[b][:3]; shift = items[b][3] if len(items[b]) > 3 else 0
                seq = HEAD + pre + seg; lp = T - len(seq)
                ids[r, lp:] = torch.tensor(seq); mask[r, lp:] = 1
                pp = torch.arange(len(seq)); pp[H + len(pre):] += shift; pos[r, lp:] = pp
                meta.append((lp + H + len(pre), H + len(pre) + shift, len(seg), off))
            c = DynamicCache()
            if len(batch) == 1:  # no padding: chunked causal prefill (memory-safe on GPU, identical math)
                row_ids = ids[0].tolist()
                for a_ in range(0, T, CH):
                    b_ = min(T, a_ + CH)
                    model(torch.tensor([row_ids[a_:b_]], device=DEV), past_key_values=c, use_cache=True,
                          logits_to_keep=1, position_ids=pos[0, a_:b_].to(DEV)[None])
            else:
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

    def items_iso(s):
        items, off = [], 0; cur = None
        for kind, k, names, ids in s["segs"]:
            if kind == "hdr":
                if cur: items.append(cur)
                cur = [[], [], off]
            cur[1] = cur[1] + ids; off += len(ids)
        items.append(cur)
        return [tuple(x) for x in items]

    def items_rand(s):
        rng = random.Random(s["seed"] * 31 + sum(map(ord, "RAND1K")))
        items, off = [], 0; cur = None
        for kind, k, names, ids in s["segs"]:
            if kind == "hdr":
                if cur: items.append(cur)
                cur = [unrelated(P_CHUNK, rng), [], off]
            cur[1] = cur[1] + ids; off += len(ids)
        items.append(cur)
        return [tuple(x) for x in items]

    def items_pos(s):
        return [(pre, seg, off, off) for (pre, seg, off) in items_iso(s)]

    PAD_TXT = ("The afternoon was quiet. A light wind moved through the trees, and the river kept its slow pace. "
               "Nothing in particular happened, and the day went on much like the one before it. ")

    def pad_ids(ntok):
        base = E(PAD_TXT); out = []
        while len(out) < ntok: out += base
        return out[:ntok]

    def items_prefix(s, mk):
        items, off = [], 0; cur = None
        for kind, k, names, ids in s["segs"]:
            if kind == "hdr":
                if cur: items.append(cur)
                cur = [mk(), [], off]
            cur[1] = cur[1] + ids; off += len(ids)
        items.append(cur)
        return [tuple(x) for x in items]

    def items_true(s):
        items, off = [], 0; cur = None
        for kind, k, names, ids in s["segs"]:
            if kind == "hdr":
                if cur: items.append(cur)
                cur = [s["body"][:off], [], off]
            cur[1] = cur[1] + ids; off += len(ids)
        items.append(cur)
        return [tuple(x) for x in items]

    def attn_kw(mask4d):
        return {"attention_mask": {"full_attention": mask4d} if USE_MASK_DICT else mask4d}

    @torch.no_grad()
    def recompute(head, iso, body_ids, S):
        """Selective recompute of body positions S starting from ISO cache (CacheBlend-style)."""
        n = len(body_ids)
        S = sorted(int(x) for x in S)
        ns = len(S)
        out = [(iso[li][0].clone(), iso[li][1].clone()) for li in range(NL)]
        if ns == 0:
            return out
        c = DynamicCache()
        pos_body = torch.arange(H, H + n, device=DEV)
        for li in range(NL):
            k, v = iso[li]
            K = torch.cat([head[li][0], rot(k, pos_body)[None].to(head[li][0].dtype)], 2)
            V = torch.cat([head[li][1], v[None].to(head[li][1].dtype)], 2)
            c.update(K, V, li)
        # Additive 4D mask [1,1,q,kv]: 0 attend, -inf block. Process S in chunks of RCH to bound RAM.
        neg = torch.finfo(torch.float32).min
        S_set = set(S)
        RCH = 512
        prev_attn = model.config._attn_implementation
        model.set_attn_implementation("eager")
        try:
            for a in range(0, ns, RCH):
                b = min(ns, a + RCH)
                m = b - a
                mask = torch.full((1, 1, m, H + n + b), neg, device=DEV, dtype=torch.float32)
                for jl in range(m):
                    j = a + jl
                    s = S[j]
                    mask[0, 0, jl, :H] = 0
                    for p in range(s):
                        if p not in S_set:
                            mask[0, 0, jl, H + p] = 0
                    mask[0, 0, jl, H + n : H + n + j + 1] = 0
                ids = torch.tensor([[body_ids[S[j]] for j in range(a, b)]], device=DEV)
                pos = torch.tensor([[H + S[j] for j in range(a, b)]], device=DEV)
                model(ids, past_key_values=c, use_cache=True, position_ids=pos, logits_to_keep=1, **attn_kw(mask))
                del mask
        finally:
            model.set_attn_implementation(prev_attn)
        Spos = torch.tensor([H + s for s in S], device=DEV)
        for li, l in enumerate(c.layers):
            Knew = rot(l.keys[0, :, -ns:], -Spos)
            Vnew = l.values[0, :, -ns:].float()
            out[li][0][:, S] = Knew
            out[li][1][:, S] = Vnew
        del c
        return out

    def select_rand(n, r, seed):
        k = max(1, int(round(r * n)))
        rng = random.Random(seed)
        return sorted(rng.sample(range(n), min(k, n)))

    def select_bound(s, r):
        n = len(s["body"]); budget = max(1, int(round(r * n)))
        starts, off = [], 0
        for kind, k, names, ids in s["segs"]:
            if kind == "hdr":
                starts.append(off)
            off += len(ids)
        nc = len(starts)
        per, extra = divmod(budget, nc)
        S = []
        for i, st in enumerate(starts):
            take = per + (1 if i < extra else 0)
            end = starts[i + 1] if i + 1 < nc else n
            S.extend(range(st, min(st + take, end)))
        return S[:budget]

    def select_name(s, r):
        n = len(s["body"]); budget = max(1, int(round(r * n)))
        fn_ch, ln_ch = defaultdict(set), defaultdict(set)
        for k, ents in enumerate(s["chunks"]):
            for name, _, _ in ents:
                f, l = name.split()
                fn_ch[f].add(k); ln_ch[l].add(k)
        pri, rest = [], []
        for lo, hi, name, ck in s["name_spans"]:
            f, l = name.split()
            toks = list(range(lo, hi))
            if len(fn_ch[f]) > 1 or len(ln_ch[l]) > 1:
                pri.extend(toks)
            else:
                rest.extend(toks)
        seen, ordered = set(), []
        for t in pri + rest:
            if t not in seen:
                seen.add(t); ordered.append(t)
        return ordered[:budget]

    def select_cb_oracle(fb, iso, r):
        n = fb[0][0].shape[1]
        budget = max(1, int(round(r * n)))
        li = 1 if NL > 1 else 0
        dk = (fb[li][0] - iso[li][0]).float().reshape(fb[li][0].shape[0], n, -1).norm(dim=-1).sum(0)
        dv = (fb[li][1] - iso[li][1]).float().reshape(fb[li][1].shape[0], n, -1).norm(dim=-1).sum(0)
        score = dk + dv
        return torch.topk(score, min(budget, n)).indices.sort().values.tolist()

    @torch.no_grad()
    def score(head, body, s):
        n = len(s["body"]); pos = torch.arange(H, H + n, device=DEV)
        c = DynamicCache()
        for li in range(NL):
            k, v = body[li]
            K = torch.cat([head[li][0], rot(k, pos)[None].to(head[li][0].dtype)], 2)
            V = torch.cat([head[li][1], v[None].to(head[li][1].dtype)], 2)
            c.update(K, V, li)
        ids = s["q"] + s["ans"][:-1]; P = H + n
        o = model(torch.tensor([ids], device=DEV), past_key_values=c, use_cache=True,
                  position_ids=torch.arange(P, P + len(ids), device=DEV)[None], logits_to_keep=len(s["ans"]))
        lp = torch.log_softmax(o.logits[0].float(), -1); a = torch.tensor(s["ans"], device=DEV)
        return lp[torch.arange(len(a)), a].sum().item(), int((lp.argmax(-1) == a).all().item())

    def body_rel_err(a, b):
        dk = max((a[li][0] - b[li][0]).abs().max().item() / (b[li][0].abs().max().item() + 1e-6) for li in range(NL))
        dv = max((a[li][1] - b[li][1]).abs().max().item() / (b[li][1].abs().max().item() + 1e-6) for li in range(NL))
        return dk, dv

    # ---- self-check: encode after true prefix == FULL & S=ALL recompute == FULL
    if not SKIP_SELFCHECK:
        sc = make_sample(77, clean=False); n = len(sc["body"]); head0, fb = full_pre(HEAD + sc["body"])
        offs = []; o = 0
        for seg in sc["segs"]:
            offs.append(o); o += len(seg[3])
        pick = [len(sc["segs"]) - 1, len(sc["segs"]) // 3, 5]
        its = [(sc["body"][:offs[p]], sc["segs"][p][3], offs[p]) for p in pick]
        eb = encode(its, n)
        for p in pick[1:]:
            e1 = encode([(sc["body"][:offs[p]], sc["segs"][p][3], offs[p])], n); a_, b_ = offs[p], offs[p] + len(sc["segs"][p][3])
            log(f"[selfcheck-nopad seg {p}] K={max((e1[li][0][:, a_:b_] - fb[li][0][:, a_:b_]).abs().max().item() for li in range(NL)):.2e} Kref={fb[0][0][:, a_:b_].abs().max().item():.2e}")
        for p in pick:
            a_, b_ = offs[p], offs[p] + len(sc["segs"][p][3])
            dk = max((eb[li][0][:, a_:b_] - fb[li][0][:, a_:b_]).abs().max().item() / (fb[li][0][:, a_:b_].abs().max().item() + 1e-6) for li in range(NL))
            dv = max((eb[li][1][:, a_:b_] - fb[li][1][:, a_:b_]).abs().max().item() / (fb[li][1][:, a_:b_].abs().max().item() + 1e-6) for li in range(NL))
            log(f"[selfcheck seg {p} off {a_}] rel max err K={dk:.4f} V={dv:.4f}")

        del eb, e1
        if CUDA: torch.cuda.empty_cache()
        iso_sc = encode(items_iso(sc), n)
        rb = recompute(head0, iso_sc, sc["body"], list(range(n)))
        dk, dv = body_rel_err(rb, fb)
        lp_full, acc_full = score(head0, fb, sc)
        lp_rc, acc_rc = score(head0, rb, sc)
        log(f"[selfcheck S=ALL recompute] rel max err K={dk:.4e} V={dv:.4e} lp_full={lp_full:.4f} lp_rc={lp_rc:.4f} dlp={abs(lp_rc-lp_full):.4f}")
        kv_tol = 3e-2 if os.environ.get("FP32", "1") == "1" or not CUDA else 1e-1  # fp16: rounding accumulates over layers; fp32 CPU passes at ~1e-5
        assert dk < kv_tol and dv < kv_tol, f"S=ALL KV mismatch K={dk} V={dv}"
        assert abs(lp_rc - lp_full) < 0.05, f"S=ALL lp mismatch {lp_rc} vs {lp_full}"
        log("[selfcheck S=ALL] PASS (oracle note: SR_CB uses FULL vs ISO layer-1 deviation = SR_CB_ORACLE)")
        del fb, iso_sc, rb, head0
        if CUDA: torch.cuda.empty_cache()

    t0 = time.time()
    res = {}
    for ctx, nev, base in [("near", N_EVAL, 5000), ("clean", N_CLEAN, 9000)]:
        rows = []
        start = int(os.environ.get("START_" + ctx.upper(), "0"))
        for i in range(SHARD + start, nev, NSHARD):
            s = make_sample(base + i, clean=(ctx == "clean"))
            t_sample = time.time()
            head, fb = full_pre(HEAD + s["body"]); n = len(s["body"])
            row = {"FULL": score(head, fb, s), "nlook": s["nlook"], "n": n, "seed": s["seed"], "i": i, "timing": {}}
            row["timing"]["FULL"] = time.time() - t_sample

            t1 = time.time()
            iso = encode(items_iso(s), n)
            row["timing"]["ISO_encode"] = time.time() - t1

            if TRUE_EVERY > 0 and (i % TRUE_EVERY == 0):
                t1 = time.time()
                mb = encode(items_true(s), n)
                row["TRUE"] = score(head, mb, s)
                row["timing"]["TRUE"] = time.time() - t1
                del mb

            for m in METH:
                t1 = time.time()
                if m == "ISO":
                    mb = iso
                elif m == "RAND1K":
                    mb = encode(items_rand(s), n)
                elif m == "ISO_POS":
                    mb = encode(items_pos(s), n)
                elif m.startswith("PAD"):
                    L_ = int(m[3:].replace("K", "000"))
                    mb = encode(items_prefix(s, lambda: pad_ids(L_)), n)
                elif m.startswith("RAND"):
                    L_ = int(m[4:].replace("K", "000"))
                    rng_ = random.Random(s["seed"] * 31 + sum(map(ord, m)))
                    mb = encode(items_prefix(s, lambda: unrelated(L_, rng_)), n)
                elif m == "KONLY":
                    mb = [(iso[li][0], fb[li][1]) for li in range(NL)]
                elif m == "VONLY":
                    mb = [(fb[li][0], iso[li][1]) for li in range(NL)]
                elif m.startswith("SR_"):
                    kind, r_s = m.split("@", 1); r = float(r_s)
                    if kind == "SR_RAND":
                        S = select_rand(n, r, s["seed"] + int(r * 1000))
                    elif kind == "SR_BOUND":
                        S = select_bound(s, r)
                    elif kind == "SR_NAME":
                        S = select_name(s, r)
                    elif kind == "SR_CB":
                        S = select_cb_oracle(fb, iso, r)
                    else:
                        raise ValueError(kind)
                    frac = len(S) / max(n, 1)
                    mb = recompute(head, iso, s["body"], S)
                    row[m + "_frac"] = frac
                    if kind == "SR_CB":
                        row[m + "_selector"] = "SR_CB_ORACLE"
                else:
                    raise ValueError(m)
                row[m] = score(head, mb, s)
                row["timing"][m] = time.time() - t1
                if m != "ISO":
                    del mb

            del fb, iso
            rows.append(row)
            json.dump({"ctx": ctx, "done": res, "rows": rows}, open(os.path.join(OUT, f"partial_{ctx}.json"), "w"), default=str)
            if CUDA: torch.cuda.empty_cache()
            log(f"[{ctx} {i}] t={time.time()-t0:.0f}s nlook={s['nlook']} n={n} " +
                " ".join(f"{k}:{v[1]}" for k, v in row.items() if isinstance(v, tuple)) +
                " | " + " ".join(f"{k}={v:.1f}s" for k, v in row["timing"].items()))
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
        tkeys = sorted({k for r in rows for k in r.get("timing", {})})
        timing = {k: float(np.mean([r["timing"][k] for r in rows if k in r["timing"]])) for k in tkeys}
        res[ctx] = dict(agg=agg, rows=rows, timing=timing)
        log(f"--- {MODEL} {ctx} L={L_CTX} n={len(rows)} mean_lookalikes={np.mean([r['nlook'] for r in rows]) if rows else 0:.1f}")
        for k in key_order:
            log(f"   {k:24s} acc={agg[k]['acc']:.2f} lp={agg[k]['lp']:.2f}")
        for k in tkeys:
            log(f"   timing {k:20s} {timing[k]:.2f}s/sample")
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
