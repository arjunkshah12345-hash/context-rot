# Poster Outline (Trifold / 48×36)

**Working title (from paper):** Encoded Alone, Lost in a Crowd: Precomputed KV Chunks Fail on Look-alike Entities Because They Never Saw Their Competitors  
**Author:** Arjun Shah  
**Suggested physical layout:** landscape 48″×36″ trifold (left | center | right), or single-sheet board with the same three columns.

---

## Three headline numbers (center masthead)

1. **94–100%** long-context accuracy at up to 30k tokens — the reader is fine; the damage is write-time.
2. **92–100%** restored with a calibrated competitor prefix (SAME + shift) vs. **4–35%** for unrelated-name prefixes of the same length.
3. **0.42–0.44 vs. 0.69** — selective recompute (even oracle CacheBlend-style) recovers essentially none of the near gap at 5–15% (≤0.29) and only about half at 50% (ISO 0.17).

---

## Panel-by-panel content

### LEFT column — Problem & method

| Block | Content |
| --- | --- |
| Title / author | Full title; Arjun Shah; link to paper/code (no email). |
| Motivation | Serving reuses KV caches encoded *in isolation*. Prior repairs treat loss as generic shift. What is actually missing? |
| Research questions | Write vs. read? Look-alikes? What must the prefix contain? Do e2e repairs / 5–50% recompute close the gap? |
| Setup | Synthetic name→city, single-token answers; models Qwen2.5-1.5B/3B, Granite-3.3-2B; RoPE-corrected KV transplant into 8k–30k contexts. Student wrote code; Kaggle GPU + cloud CPU. |
| Method schematic | Encode block under source prefix \(P\) → un-RoPE / re-RoPE → splice → score city token. |

**Reuse from paper:**

- `analysis/fig1_decomposition.pdf` (Fig. 1 — write/read decomposition)
- Numbers from `paper/main.tex` Table `tab:decomp` (also printable as a small inset table)

### CENTER column — Core positive findings (transplants)

| Block | Content |
| --- | --- |
| Headline strip | The three headline numbers above. |
| Finding 1 | Damage is **write-time** and late-layer; W drops to 0.28–0.50; R stays 0.91–1.00. W_K ~0.03 is a **K/V inconsistency** artifact, not key localization. |
| Finding 2 | Prefixes need **competitors**: SAME 0.31–1.00 (0.92–1.00 +shift) vs. unrelated 0.04–0.35. Fisher \(p\le 3\times10^{-3}\) in all 12 cells. |
| Finding 3 | **Dose** rises monotonically; ~⅓ competitors gets most of the way. FIRST-only / LAST-only fail vs. mixed (both confusion modes needed). |
| Finding 4 | ~**250 tokens** target-aware competitors can restore 1.00 (Qwen2.5-3B / Granite); query-agnostic spread recovers only **19–77%**. |

**Reuse from paper:**

- `analysis/fig3_prefix_type.pdf` (Fig. 3 — prefix content)
- `analysis/fig4_dose.pdf` (Fig. 4 — dose + FIRST/LAST)
- Optional: `analysis/fig2_source_length.pdf` (Fig. 2 — source length / mean shift) if space

### RIGHT column — Negative results, honesty, takeaways

| Block | Content |
| --- | --- |
| E2E gap | Fully query-agnostic chunking: near ≤0.42 vs. FULL 0.69; clean ≤0.66 vs. 0.97 (`paper/tab_e2e.tex`). Contrast ≈ RAND (McNemar \(p=0.815\)). Mean-shift **hurts** when applied to every chunk. |
| Selective recompute | At 5–15%, even **oracle** SR_CB reaches only 0.19/0.25 near vs. ISO 0.17 vs. FULL 0.69 — essentially none of the gap. At 50%, SR_BOUND (0.44) and oracle SR_CB (0.42) significantly beat ISO yet remain well below FULL, with CPU wall time already above FULL prefill (`paper/tab_exp9.tex`). |
| K/V mixes | KONLY and VONLY = 0.00 near — worse than consistent ISO. |
| Interpretation | Representations of “Jane Smith” must be written while attending to Jane-X / Y-Smith competitors. |
| Limitations | Synthetic task; e2e on one model; SR budgets 5–50% (SR_NAME 5–15%); oracle selector; no claim CacheBlend fails on natural RAG. |
| Takeaway | Competitor-aware write-time encoding matters; selective recompute is slow and costly under dense collisions. |

**Reuse from paper:**

- `analysis/fig5_contrast_prefix.pdf` (Fig. 5 — target-aware vs. ALL)
- Compact reprint of `paper/tab_exp9.tex` (selective recompute / K/V)
- Optional compact `paper/tab_e2e.tex`

---

## Suggested visual hierarchy

1. Title spanning top of center (or full width).
2. Three headline number callouts under title.
3. Left: schematic + Fig. 1.
4. Center: Figs. 3–4 (primary story).
5. Right: Fig. 5 + exp9 table strip + limitations box (honest negatives in equal visual weight to positives).

---

## 30-second judge pitch

“When systems cache a document’s KV states alone and reuse them later, accuracy can crash—but not because long contexts can’t be read. On a name-to-city task, full long-context accuracy stays 94–100% at up to 30k tokens. The damage is write-time: isolated chunks never saw look-alike names, so they can’t discriminate later. Encoding after competitor names restores up to 92–100% in controlled transplants. But end-to-end, query-agnostic fixes and even 5–15% selective recompute—including an oracle CacheBlend-style selector—don’t close the gap. Isolated caches fail when competitors exist because they never saw them.”

---

## 2-minute judge pitch

1. **Hook (15s):** RAG servers reuse precomputed KV chunks. Papers propose recompute a few tokens or apply a mean shift. I asked what information isolation actually removes.
2. **Method (20s):** Synthetic directory: “First Last lives in City.” Three 1.5–3B models. Transplant a block’s RoPE-corrected KV into an 8k–30k context under controlled prefixes. I wrote the code; ran on Kaggle GPUs and cloud CPU.
3. **Write-time (25s):** Reading long-written KV from short positions is nearly free (0.91–1.00). Writing with no prefix drops to 0.28–0.50. Mixing isolated keys with full values (or the reverse) collapses to ~0–3%—a consistency artifact, not “the bug is in the keys.”
4. **Competitors (30s):** A 2k unrelated-name prefix recovers only 4–35%; colliding-name competitors recover 31–100% (92–100% with calibrated shift). Both first- and last-name look-alikes are required. ~250 target-aware tokens can fully restore in transplants; spreading across all entities dilutes to 19–77%.
5. **Honest negatives (25s):** Fully query-agnostic e2e leaves a large gap (near ≤0.42 vs. 0.69). Contrast isn’t better than a random same-length prefix. Mean-shift hurts globally. Selective recompute (even with an oracle selector) recovers essentially none of the gap at 5–15% (≤0.29) and only about half at 50% (0.42–0.44 vs. FULL 0.69).
6. **Close (10s):** The missing ingredient is write-time exposure to the structure of competition—not just “some prefix” or a small recompute budget on this synthetic directory.

---

## 10 likely judge questions (concise honest answers)

1. **Is this just “Lost in the Middle” / context rot from length?**  
   No. Long-context accuracy stays 94–100% at up to 30k tokens; the failure mode is isolated *write-time* KV reuse under look-alikes, not reading a long full-prefill context.

2. **Did you invent a new serving system that beats CacheBlend?**  
   No. Contributions are mechanistic. On this synthetic directory, selective recompute (including an oracle selector) recovers essentially none of the gap at 5–15% and only about half at 50%; that is **not** a claim that CacheBlend fails on natural RAG.

3. **Why should we trust the transplant?**  
   Self-check: transplanting from the long context itself matches full prefill. End-to-end, TRUE (encode each chunk after its real preceding text) matches FULL on all 80 samples.

4. **What does the ~3% key-only result mean?**  
   It mixes isolated keys with full-context values (inconsistency). End-to-end KONLY and VONLY both go to 0.00 and are worse than consistent ISO—so it does **not** prove damage lives only in keys.

5. **Does a mean shift fix isolation?**  
   Only when the source already had enough same-genre prefix (\(S\ge500\) in transplants). At \(S=0\) it can hurt (e.g., Qwen2.5-3B 0.34→0.19). Applied to every e2e chunk, it generally hurts.

6. **Why do FIRST-only or LAST-only prefixes fail?**  
   The test context has both confusion modes; the block must be written against both. Mixed competitors reach 0.96–1.00 with shift; FIRST 0.15–0.73 and LAST 0.06–0.60.

7. **Can query-agnostic contrast prefixes solve deployment?**  
   Not on this task: e2e CONTRAST ≈ RAND (McNemar \(p=0.815\)), and both remain far below FULL.

8. **Sample size / statistics?**  
   \(n=32\) or \(48\) per cell; 95% Wilson CIs; Fisher (unpaired, conservative) for transplants; exact McNemar for paired e2e.

9. **Limitations?**  
   Synthetic single-token name→city; e2e/SR on one model (Qwen2.5-1.5B CPU); SR budgets 5–50% (SR_NAME 5–15%); oracle SR_CB uses FULL layer-1 KV; no matched-compute claim vs. EPIC/SurroKV/natural RAG.

10. **What would you do next?**  
    Test natural RAG with real entity collisions; compare recompute and surrogate-context baselines at matched compute; study whether competitor-aware encoding can be made query-agnostic without diluting the dose.
