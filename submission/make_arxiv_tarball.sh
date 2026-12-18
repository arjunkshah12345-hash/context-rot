#!/usr/bin/env bash
# Build a flat arXiv source tarball from paper/ + analysis/ figures.
# Does NOT modify paper/main.tex in the repo; only rewrites paths in the copy.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT_TGZ="${ROOT}/submission/arxiv_source.tar.gz"
STAGE="$(mktemp -d "${TMPDIR:-/tmp}/arxiv_stage.XXXXXX")"
SRC="${STAGE}/arxiv_source"

cleanup() { rm -rf "${STAGE}"; }
trap cleanup EXIT

mkdir -p "${SRC}"

# Core TeX sources
cp "${ROOT}/paper/main.tex" "${SRC}/main.tex"
cp "${ROOT}/paper"/tab_*.tex "${SRC}/" 2>/dev/null || true

# Optional bib artifacts (paper currently inlines thebibliography)
shopt -s nullglob
for f in "${ROOT}/paper"/*.bib "${ROOT}/paper"/*.bbl; do
  cp "$f" "${SRC}/"
done
shopt -u nullglob

# Figures referenced from main.tex as ../analysis/fig*.pdf
shopt -s nullglob
figs=("${ROOT}/analysis"/fig*.pdf)
if ((${#figs[@]} == 0)); then
  echo "error: no analysis/fig*.pdf found" >&2
  exit 1
fi
cp "${figs[@]}" "${SRC}/"
shopt -u nullglob

# Flatten includegraphics paths in the tarball copy only
python3 - "${SRC}/main.tex" <<'PY'
import re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
text2, n = re.subn(
    r"(\\includegraphics(?:\[[^\]]*\])?\{)(?:\.\./)?analysis/",
    r"\1",
    text,
)
open(path, "w", encoding="utf-8").write(text2)
print(f"rewrote {n} includegraphics path(s)")
# verify targets exist
import os
root = os.path.dirname(path)
figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", text2)
missing = [f for f in figs if not os.path.isfile(os.path.join(root, f))]
if missing:
    raise SystemExit(f"missing figures in stage: {missing}")
print("figures ok:", ", ".join(figs))
PY

# Pack
rm -f "${OUT_TGZ}"
tar -czf "${OUT_TGZ}" -C "${STAGE}" arxiv_source

echo "Wrote ${OUT_TGZ}"
echo "Contents:"
tar -tzf "${OUT_TGZ}" | sed 's/^/  /'
