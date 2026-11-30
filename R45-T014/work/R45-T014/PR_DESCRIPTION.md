# R45-T014: invariant tests for BipartiteGraphDFS

Base: S-AI-Projects fork (`s-and-ai-ru-2/Java`), compare branch `R45-T014`. Not for upstream.

## What changed
- New `BipartiteGraphDFSInvariantTest` (JUnit 5) in `src/test/java/com/thealgorithms/datastructures/graphs/`.
- Contract/invariant Javadoc added next to `isBipartite` (see CONTRACT_SNIPPET.md).
- No behaviour change to the implementation or public interface.

## Invariant and why it is checked this way
The class exposes only `isBipartite(int, ArrayList<ArrayList<Integer>>) -> boolean`; the DFS helper is private, so a
visit list cannot be observed. The task invariant (each reachable vertex entered once, cycle cannot loop forever,
unreachable D untouched) is therefore checked through its observable consequences: termination within 2 s on the
cycle, correct result, isolated D never changing the result, `adj` not mutated, repeat calls identical.

Justification: a vertex is coloured before recursion and recursion only enters uncoloured vertices, so each vertex
is entered once and recursion depth is bounded by v.

## Evidence (work/R45-T014/)
- Fixture A->B, B->C, C->A + isolated D, start at A: terminates, result false (odd cycle).
- 150 seeded cases (seed 20261130, 1 <= v <= 8, symmetric lists, no self-loops/duplicates), compared with an
  independent BFS oracle; half built bipartite by construction.
- Mutation check: disabling the colour-conflict test in a temporary copy makes the tests fail.
- Command: <paste work/R45-T014/actual_command.txt>   Tests run: <paste tests_run from results.json>

Remove `work/R45-T014/` before any later upstream branch.
