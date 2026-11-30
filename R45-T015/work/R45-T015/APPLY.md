# Apply and submit (task step 6)

From the root of your clone of https://github.com/s-and-ai-ru-2/Java (JDK 21, Maven, Python 3):

    git fetch origin && git switch student/2601010449
    git switch -c R45-T015
    unzip -o /path/to/R45-T015.zip          # adds src/test/... and work/R45-T015/
    python3 work/R45-T015/check.py          # must print ALL CHECKS PASSED
    git add src work/R45-T015
    git commit -m "Add controlled-state tests for HowManyTimesRotated (R45-T015)"
    git push -u origin R45-T015

Open the PR with base = the S-AI-Projects fork (not TheAlgorithms/Java), use PR_DESCRIPTION.md as the body, fill in
the command and test count from results.json, link the issue, and request instructor review.

If a baseline value differs from the hand-calculated one on your pinned commit, do not change the expectation:
record the mismatch and explain it in the PR.
