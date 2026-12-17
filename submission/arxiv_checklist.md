# arXiv Submission Checklist

**Paper:** Encoded Alone, Lost in a Crowd: Precomputed KV Chunks Fail on Look-alike Entities Because They Never Saw Their Competitors  
**Source of record:** `paper/main.tex` (do not edit for packaging; packaging rewrites paths only inside the tarball copy)  
**Build tool:** `tectonic`

---

## 1. Suggested categories

| Role | Category | Rationale |
| --- | --- | --- |
| **Primary** | **cs.CL** (Computation and Language) | Core claim is about how LLMs encode / retrieve entities in long contexts and how isolated KV writes affect answer accuracy. |
| **Cross-list** | **cs.LG** (Machine Learning) | Methods are controlled ablations, cache-reuse systems comparisons, and statistical evaluation of model behavior under serving-style KV reuse. |

---

## 2. Endorsement explanation (if asked)

This is an empirical / mechanistic ML systems + NLP paper on key–value cache reuse for long-context and RAG serving. It reports controlled transplant experiments and end-to-end negative results on open 1.5–3B instruction models. It is appropriate for **cs.CL** (language-model behavior / retrieval) with a **cs.LG** cross-list (learning systems / evaluation methodology). No new foundational math claim requiring specialized endorsement beyond standard cs.CL/cs.LG practice is made.

If endorsement is required for a new account: request from an endorser active in cs.CL or cs.LG who can vouch that the work is a serious computational study of LLM context / cache behavior (not spam). Point them at the compiled PDF and the public code/results in the repository.

---

## 3. Suggested “Comments” field

```text
12 pages, 5 figures
```

(Page count from current `paper/main.pdf`; figures are Fig. 1–5 in `analysis/fig{1..5}_*.pdf`.)

Optional longer comments (still keep short):

```text
12 pages, 5 figures. Code and per-sample logs to be released with the paper.
```

---

## 4. License recommendation

**Recommend: Creative Commons Attribution 4.0 International (CC BY 4.0).**

- Standard permissive choice for ML/NLP preprint reuse (quoting, redistribution, derivative works with attribution).
- Compatible with later conference submission for many venues that allow arXiv preprints (always re-check the target venue’s dual-submission / preprint policy before camera-ready).
- Avoid non-commercial-only licenses unless a specific venue or advisor requires them; CC BY maximizes reuse of figures/tables with attribution.

---

## 5. Build the source tarball

From the repository root:

```bash
bash submission/make_arxiv_tarball.sh
```

The script:

1. Creates a temporary directory.
2. Copies `paper/main.tex`, `paper/tab_*.tex`, and `analysis/fig*.pdf`.
3. Copies any `paper/*.bib` / `paper/*.bbl` if present (this paper currently inlines the bibliography in `main.tex`, so none may exist).
4. Rewrites `\includegraphics{../analysis/...}` paths in the **tarball copy only** so figures resolve in a flat layout.
5. Writes `submission/arxiv_source.tar.gz` (gitignored; **do not commit**).

### Verify compilation from the tarball

```bash
tmpdir=$(mktemp -d)
tar -xzf submission/arxiv_source.tar.gz -C "$tmpdir"
( cd "$tmpdir"/arxiv_source && tectonic main.tex )
```

Expect a clean `main.pdf` in the extracted directory. Do not commit the PDF from this check.

---

## 6. Upload steps (manual on arxiv.org)

1. Create / log into arXiv account; complete authorship identity as required.
2. Start a new submission → **cs.CL**, cross-list **cs.LG**.
3. Upload `submission/arxiv_source.tar.gz` (or the unpacked sources if the UI prefers).
4. Set title and abstract to match `paper/main.tex` (abstract is the LaTeX abstract environment).
5. Authors: Arjun Shah (no email in the PDF metadata beyond what arXiv’s form requires privately).
6. Comments: `12 pages, 5 figures`.
7. License: **CC BY 4.0**.
8. Preview the auto-built PDF; confirm figures and tables render; fix only packaging issues (pathing), not scientific content, unless a real error is found.
9. Submit; save the arXiv ID when assigned.

---

## 7. Pre-flight checklist

- [ ] `paper/main.tex` unchanged by this packaging work
- [ ] Tarball built via `submission/make_arxiv_tarball.sh`
- [ ] `tectonic` succeeds on extracted tarball
- [ ] `submission/arxiv_source.tar.gz` is listed in `.gitignore` and not committed
- [ ] No secrets, API keys, or email addresses in submission materials
- [ ] All numeric claims match `main.tex` / `tab_*.tex`
- [ ] Categories cs.CL + cs.LG, comments `12 pages, 5 figures`, license CC BY 4.0
