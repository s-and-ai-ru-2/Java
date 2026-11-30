#!/usr/bin/env bash
# Step 6. Run from repo root (clone of https://github.com/s-and-ai-ru-2/Java).
set -e
git fetch origin && git checkout student/2601010449
git checkout -b R45-T013
python3 work/R45-T013/apply_doc.py
python3 work/R45-T013/check.py          # must print OK before committing
git add src/test src/main work/R45-T013
git commit -m "R45-T013: reference-comparison tests for FairShareScheduling.addWeight"
git push -u origin R45-T013
echo "Open PR: base = s-and-ai-ru-2/Java (NOT TheAlgorithms/Java), paste PR_DESCRIPTION.md, request instructor review."
echo "Later upstream branch: git rm -r work/R45-T013"
