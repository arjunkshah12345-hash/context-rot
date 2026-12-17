# ISEF Official Abstract

**Project title:** Encoded Alone, Lost in a Crowd: Precomputed KV Chunks Fail on Look-alike Entities Because They Never Saw Their Competitors

---

**(a) Purpose of the research.**  
Serving systems reuse key–value (KV) caches of text chunks encoded in isolation and later spliced into long contexts. Prior repairs treat loss as generic shift. This project asks what isolated chunk KV lacks, when look-alikes matter, and whether repairs close the gap.

**(b) Procedures.**  
The student wrote all code and ran all experiments on Kaggle T4 GPUs (transplants) and cloud CPU (end-to-end and selective recompute). On synthetic name→city retrieval with single-token answers, RoPE-corrected KV transplants in Qwen2.5-1.5B/3B and Granite-3.3-2B spliced record blocks into 8k–30k contexts under controlled prefixes. Prefix content, competitor dose, mean-shift, query-agnostic encoding, and CacheBlend-style selective recomputation at 5–15% budgets were tested (Fisher/McNemar tests; Wilson intervals).

**(c) Results.**  
Long-context retrieval barely degraded (94–100% at 30k tokens), but writing without a prefix dropped to 28–50%. Mixing isolated and full-context keys/values was catastrophic (key-only ~3%; end-to-end KONLY/VONLY 0.00)—a K/V inconsistency artifact. A 2k colliding-name prefix recovered 31–100% (92–100% with calibrated shift) versus 4–35% for unrelated names; ~250 target-aware tokens restored 100% in transplants, while spreading across entities recovered only 19–77%. End-to-end chunking left a gap to full prefill (near ≤0.42 vs. 0.69; clean ≤0.66 vs. 0.97). Selective recomputation at 5–15% recovered essentially none of the gap, even with an oracle CacheBlend-style selector (≤0.29 vs. ISO 0.17 vs. FULL 0.69). Mean-shift hurt under every-chunk application.

**(d) Conclusions / applications.**  
Isolated KV chunks fail under look-alikes because write-time representations never saw competitors. Target-aware contrast prefixes repair controlled transplants, but query-agnostic pipelines and low-budget selective recompute do not close the gap on this synthetic directory, motivating competitor-aware caching for RAG serving.

---

**Word count:** 250 (body sections a–d, excluding title/headers/labels)
