# Apply and submit (task step 6)

From the root of your clone of https://github.com/s-and-ai-ru-2/Java (JDK 21, Maven, Python 3):

    git fetch origin && git switch student/2601010449
    git switch -c R45-T014
    unzip -o /path/to/R45-T014.zip          # adds src/test/... and work/R45-T014/
    # paste CONTRACT_SNIPPET.md above isBipartite in BipartiteGraphDFS.java
    python3 work/R45-T014/check.py          # must print ALL CHECKS PASSED
    git add src work/R45-T014
    git commit -m "Add invariant tests for BipartiteGraphDFS (R45-T014)"
    git push -u origin R45-T014

Then open a PR with base = the S-AI-Projects fork (not TheAlgorithms/Java), use PR_DESCRIPTION.md as the body,
link the issue, and request instructor review.

If check.py reports a mismatch on the "literal directed" fixture, do not edit the expectation: record it and
explain it in the PR (the pinned source may differ from the version I could see).
