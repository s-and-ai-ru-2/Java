#!/usr/bin/env bash
# Usage: ./apply.sh /path/to/your/clone-of-s-and-ai-ru-2/Java
set -euo pipefail
REPO="$1"; HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO"
git fetch origin
git checkout student/2601010449
git checkout -b R45-T012
cp -r "$HERE/src" "$HERE/work" .
echo "Now add the Javadoc from JAVADOC_SNIPPET.md to TortoiseHareAlgo.java, then:"
echo "  python3 work/R45-T012/check.py"
echo "  git add -A && git commit -m 'R45-T012: document and test TortoiseHareAlgo boundary behavior'"
echo "  git push -u origin R45-T012   # open PR with base = s-and-ai-ru-2/Java"
