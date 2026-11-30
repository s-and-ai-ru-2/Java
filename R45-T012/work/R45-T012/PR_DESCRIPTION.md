## R45-T012 (2 of 5): Boundary cases for `Node` in TortoiseHareAlgo.java

**Student:** Sonali Verma (2601010449) | **Branch:** `R45-T012` (from `student/2601010449`)
**Base:** s-and-ai-ru-2/Java (organisation fork, NOT upstream)

### What changed
- Added `TortoiseHareAlgoBoundaryTest` (JUnit 5): empty, 1, 2, 3, 4, 5-node lists with literal inputs and hand-computed expected outputs, written before touching the implementation.
- Documented the supported boundary in Javadoc on `TortoiseHareAlgo` (empty list -> `null`; even length -> second middle). No behavior or guard changes; no failing regression was found.

### Evidence
`python3 work/R45-T012/check.py` -> see `work/R45-T012/evidence.json` (command, test count, source line numbers, tool versions) and `boundary_table.md`.

### Not done
No arbitrary exceptions added; null element values and external Node construction are left undefined per the source. `work/R45-T012/` must be removed from any later upstream branch.
