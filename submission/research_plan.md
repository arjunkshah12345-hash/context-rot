# ISEF Research Plan

**Project title:** Encoded Alone, Lost in a Crowd: Precomputed KV Chunks Fail on Look-alike Entities Because They Never Saw Their Competitors  
**Student researcher:** Arjun Shah  
**Paper source of record:** `paper/main.tex` (built with `tectonic`)

---

## 1. Rationale

Long-context LLM serving and retrieval-augmented generation (RAG) amortize prefill by caching KV states of documents or memory chunks and reusing them in new contexts (CacheBlend, EPIC, APE, CacheClip, ProphetKV, and related systems). Because each chunk is encoded without the text that will precede it at inference time, the cached keys and values differ from those full prefill would produce.

Prior work measures the accuracy cost and proposes repairs: selectively recomputing tokens, sharing a prefix to normalize attention sinks, applying a per-chunk mean shift, or learning link tokens / patches. Those repairs answer *how much* to correct, not *what is missing*. This project studies the mechanistic question: what information does a chunk’s KV acquire from its preceding context that isolated encoding lacks, and when does that information matter—especially when the long context contains look-alike entities?

---

## 2. Research question(s)

1. Under RoPE-corrected KV transplants, is the accuracy damage from isolated chunk encoding primarily a **write-time** or **read-time** problem, and where in the network (layers / keys vs. values) does it appear?
2. Does the damage occur mainly when the long context contains **look-alike entities** (shared first or last names), rather than as a generic length or “has preceding text” effect?
3. What must a **source prefix** contain to restore accuracy—length, genre, or competitors of the chunk’s own entities—and how does competitor **dose** and **structure** (first-name-only vs. last-name-only vs. both) matter?
4. In a **fully query-agnostic end-to-end** setting (every chunk encoded independently), do contrast prefixes, mean-shift corrections, or **selective recomputation at 5–15% budgets** close the gap to full prefill on a synthetic directory with colliding names?

---

## 3. Hypotheses

**H1 (write-time damage).** Isolated encoding damages the block’s write-time representation; reading long-written KV from short positions is nearly free, while writing without a prefix substantially hurts accuracy.

**H2 (look-alike dependence).** Accuracy loss is severe mainly under near-name (look-alike) fillers, not merely from long context length.

**H3 (competitors, not genre).** Encoding after prefixes whose names collide with the target restores accuracy far more than equal-length unrelated-name or WikiText prefixes; both first- and last-name competitor types are needed; accuracy rises with competitor fraction.

**H4 (dilution / query-agnostic limits).** Spreading a fixed competitor budget across many entities dilutes repair relative to a target-aware contrast prefix. In a fully query-agnostic all-chunked pipeline, contrast prefixes may not beat length-matched unrelated prefixes, mean-shift may not transfer, and selective recompute at small budgets may fail to close the gap on this synthetic directory.

**H5 (K/V consistency).** Mixing keys and values from different encodings is catastrophic and does **not** localize damage to keys alone; earlier key-only failures can reflect K/V inconsistency.

---

## 4. Procedures / methodology

### 4.1 Student role and compute

The student designed the experiments, wrote the code, ran the experiments, and analyzed the logged results. Transplant studies ran on **Kaggle T4 GPUs**; end-to-end and selective-recompute tests ran on **cloud CPU** (fp32 for the reported e2e/exp9 setting).

### 4.2 Task

Each sample is a chat prompt: a filler context of \(L\) tokens, a “Current records:” block of \(N\) lines of the form “- *First Last* lives in *City*.”, and the question “Which city does *target* live in?”. Scoring uses log-probability and top-1 accuracy of the first token of the correct city after “City:”. Filler kinds: **near** (look-alike names), **far** (unrelated names), **text** (WikiText-103).

### 4.3 Models

Qwen2.5-1.5B-Instruct (28 layers), Qwen2.5-3B-Instruct (36), IBM Granite-3.3-2B-Instruct (40); fp16 with SDPA and chunked prefill of 1024 tokens for GPU transplants; e2e/exp9 on Qwen2.5-1.5B-Instruct in CPU fp32.

### 4.4 KV transplant protocol

Encode a records block under a controlled source prefix, un-rotate keys (pre-RoPE), re-rotate to the target position, and splice into a long context (8k–30k tokens). Vary source-prefix length and content; apply optional per-layer mean-shift corrections calibrated on held-out samples. Self-check: transplanting from the long context itself reproduces full-prefill scores.

### 4.5 Ablations

- Write/read decomposition (R, W, W_K, W_V, W_tgt, late-layer restrictions).
- Source-prefix length and offline mean-shift transfer across lengths/genres.
- Prefix type: WikiText vs. unrelated names vs. colliding names; dose–response; FIRST vs. LAST vs. mixed competitors.
- Target-aware vs. query-agnostic contrast prefixes.
- End-to-end query-agnostic encodings: ISO, SHARED, CONTRAST, RAND, TRUE vs. FULL.
- Selective recomputation at 5% and 15% budgets with random, boundary, name-token, and oracle CacheBlend-style selectors; KONLY/VONLY consistency checks.

### 4.6 Evaluation sample sizes (from paper)

Write/read and source-length curves: \(n=32\). Prefix/dose/transfer cells: \(n=48\). End-to-end near \(n=48\), clean \(n=32\).

---

## 5. Risk and safety

- **Human subjects:** none. No surveys, interviews, or personally identifiable data.
- **Vertebrate animals:** none.
- **Hazardous chemicals / biological agents / controlled substances:** none.
- **Nature of work:** computational only—open-weight language models, synthetic name/city records, and public text (WikiText-103) used as filler.
- **Physical safety:** standard computer use; no lab equipment beyond consumer/cloud GPUs and CPUs.
- **Data privacy:** synthetic entities; no real people’s addresses or private records.
- **Dual use:** results concern accuracy of cache reuse in LLM serving; no generation of malware, weapons, or surveillance systems.

---

## 6. Data analysis

- Primary metric: top-1 accuracy of the first answer token; secondary: per-sample log-probability differences.
- Interval estimates: **95% Wilson confidence intervals** on accuracy proportions.
- Transplant comparisons across independent arms: **unpaired Fisher exact tests** (conservative when paired rows are unavailable).
- End-to-end paired methods on the same samples: **exact McNemar tests** (binomial on discordant pairs) and Wilcoxon signed-rank tests on per-sample \(\Delta\)log-prob (`analysis/stats_paired.py`).
- Sanity checks: TRUE matching FULL on all 80 e2e samples; full-set selective recompute reproducing FULL (relative KV error \(5\times10^{-6}\)).

All reported numbers in posters/abstracts must match `paper/main.tex` and its tables (`tab_e2e.tex`, `tab_exp9.tex`, `tab_transfer.tex`).

---

## 7. Bibliography

Citations below are taken only from the paper bibliography in `paper/main.tex` (no new sources added).

1. N. F. Liu, K. Lin, J. Hewitt, A. Paranjape, M. Bevilacqua, F. Petroni, and P. Liang. Lost in the middle: How language models use long contexts. arXiv:2307.03172, 2023. TACL 2024.

2. K. Hong, A. Troynikov, and J. Huber. Context Rot: How increasing input tokens impacts LLM performance. Chroma Technical Report, July 2025. https://www.trychroma.com/research/context-rot

3. J. Yao, H. Li, Y. Liu, S. Ray, Y. Cheng, Q. Zhang, K. Du, S. Lu, and J. Jiang. CacheBlend: Fast large language model serving for RAG with cached knowledge fusion. arXiv:2405.16444, 2024.

4. J. Hu, W. Huang, W. Wang, H. Wang, T. Hu, Q. Zhang, H. Feng, X. Chen, Y. Shan, and T. Xie. EPIC: Efficient position-independent caching for serving large language models. arXiv:2410.15332, 2024.

5. Y. Peng, Z. Tang, and W. Jia. Where should a KV-cache repair budget go? Distractor structure and contextual compatibility in non-prefix reuse. arXiv:2611.06397, 2026.

6. J. Yang, B. Hou, W. Wei, et al. KVLink: Accelerating large language models via efficient KV cache reuse. arXiv:2502.16002, 2025.

7. X. Yang, T. Chen, B. Chen. APE: Faster and longer context-augmented generation via adaptive parallel encoding. arXiv:2502.05431, 2025.

8. B. Yang, Q. Leng, J. Zeng, et al. CacheClip: Accelerating RAG with effective KV cache reuse. arXiv:2510.10129, 2025.

9. S. Wang, J. Chen, Y. Pan, et al. ProphetKV: User-query-driven selective recomputation for efficient KV cache reuse in retrieval-augmented generation. arXiv:2602.02579, 2026.

10. N. P. Pandey, J. Kong, L. Hu, et al. AgentKVShift: Efficient KV cache reuse for agentic memory systems. arXiv:2607.21604, 2026.

11. B. Ma, J. Eitzinger, H. Koestler, et al. Kamera: Unified position-invariant multimodal KV cache for training-free reuse. arXiv:2606.23581, 2026.

12. X. Chen, J. Dong, C. Ke, et al. ATTUNER: Recomputation-free agentic context KV reuse. arXiv:2609.36722, 2026.

13. C. Lee, M. Seok, J. Jin, et al. SEAL: Scaling to emphasize attention for long-context retrieval. arXiv:2501.15225, 2025.

14. X. Ye, W. Zhang, F. Yin, et al. DySCO: Dynamic attention-scaling decoding for long-context language models. arXiv:2602.22175, 2026.

15. Y. Liu. Length is cheap, competition is not: Attention predicts context rot in retrieval. arXiv:2611.04169, 2026.
