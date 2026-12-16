# Context Rot in Reused KV Caches

Serving systems reuse key–value (KV) caches computed for a text chunk in isolation and later spliced into a longer context. This work shows the accuracy loss is not a generic distribution shift: it is write-time damage carried mainly by late-layer keys, and it appears almost only when the context contains look-alike entities. In controlled transplants, encoding a chunk after a short list of competitors of its own entities restores full-context accuracy; in a fully query-agnostic end-to-end setting, contrast prefixes help over isolated encoding but leave a large gap to full prefill.

- **Paper (PDF):** [paper/main.pdf](paper/main.pdf) · also [docs/paper.pdf](docs/paper.pdf)
- **Project site:** https://arjunkshah12345-hash.github.io/context-rot/

## Layout

| Path | Contents |
|------|----------|
| `analysis/` | Figure generation and plotting |
| `kaggle/` | Experiment scripts (T4 GPU notebooks/scripts; `exp8cpu` for CPU) |
| `exp1`–`exp6/` | Local experiment entry points |
| `results/` | Logged per-sample outputs |
| `paper/` | LaTeX source and PDF |
| `docs/` | GitHub Pages site |

## Rebuild the paper

```bash
cd paper && tectonic main.tex
```

## Reproduce experiments

- **GPU (Kaggle T4):** scripts under `kaggle/expN` (and sibling folders such as `exp2a`, `exp3b`, …).
- **CPU sharded run:** `kaggle/exp8cpu` with `DEV=cpu`, plus shard index `SHARD` and total shards `NSHARD`.
