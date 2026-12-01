# Boundary table: `BipartiteGraphDFS.isBipartite` (R45-T014 / Issue #59)

Expected boolean results were calculated by hand from the odd-cycle rule. `work/R45-T014/check.py` recomputes them with an independent BFS colouring (colour `0`/`1`, queue, not the DFS in the class).

Source: `src/main/java/com/thealgorithms/datastructures/graphs/BipartiteGraphDFS.java`.

| Partition | Input | Expected | Why | Source lines |
|---|---|---|---|---|
| Valid boundary (empty graph) | `v = 0`, `adj` null or `[]` | `true` | No vertex is examined, so there is no odd cycle. `adj` is not read. | 99 (`new int[v + 1]`), 101 (`i < v`) |
| Valid boundary (smallest graph) | `v = 1`, neighbour list `[]` | `true` | A single vertex has no cycle. | 49 (`color[node] = 1`), 51 (empty iteration) |
| Other side of that boundary (odd cycle of length 1) | `v = 1`, neighbour list `[0]` | `false` | The only neighbour is the vertex itself, so the two colours clash. | 57 (`color[it] == color[node]`) |
| Valid boundary (smallest edge) | `v = 2`, undirected edge `0-1`, `adj.size() == 2` | `true` | One edge is 2-colourable. This is the shortest accepted list. | 98 (signature), 101 (`i < v`) |
| High side of list length | `v = 2`, edge `0-1`, plus one extra empty list | `true` | The loop never starts at index `2`, and nothing references it. | 101 (`i < v`) |
| Low side of list length (unsupported) | `v = 2`, only one list | `IndexOutOfBoundsException` | Vertex `1` is visited and `adj.get(1)` is missing. | 51 (`adj.get(node)`), 101 |
| Valid interior (no cycle) | path `0-1-2` | `true` | A path has no cycle. Representative true result. | 91–92, 53 (`1 - color[node]`) |
| Other side (smallest simple odd cycle) | triangle `0-1-2-0` | `false` | A 3-cycle is not 2-colourable. Representative false result. | 57, 91–92 |
| Isolated vertex, both results | path plus vertex `3`; triangle plus vertex `3` | `true`; `false` | An isolated vertex adds no edge, so the previous result stays. | 101 (every index `0 .. v-1` is started) |
| Valid interior (smallest simple even cycle) | cycle `0-1-2-3-0` | `true` | A 4-cycle is 2-colourable. Opposite side of the triangle. | 53, 57 |
| Valid interior (components) | edges `0-1` and `2-3` | `true` | Each component is an edge. | 101–104 |
| Other side (one non-bipartite component) | edge `0-1` plus triangle `2-3-4` | `false` | One odd component makes the whole graph fail. | 104 (`return false`) |
| Valid interior | `K2,2` on vertices `0,1` and `2,3` | `true` | Every edge runs between the two parts. | 53 |
| Valid interior (class example) | edges `0-1`, `0-2`, `1-2`, `2-3` | `false` | Vertices `0,1,2` form a triangle. | 57 |
| Outside the symmetry contract | lists `[1]`, `[2]`, `[0]`, `[]` | `false` (observed) | Not a symmetric input. Hand colouring from vertex `0` uses colours `1,0,1` and then vertex `2` meets vertex `0` with the same colour. Checked again by directed BFS. | 52–57 |
| Unsupported neighbour, low side of `0` | `v = 1`, neighbour `-1` | `ArrayIndexOutOfBoundsException` | Colour lookup rejects a negative index. | 52 (`color[it]`) |
| Unsupported neighbour, high side of `v - 1` | `v = 2`, neighbour `2` | `IndexOutOfBoundsException` | The colour array has length `v + 1`, so index `2` is stored, then `adj.get(2)` fails. | 99 (`v + 1`), 51 |
| Unsupported nulls | `v = 1` and a null `adj`, null list, or null neighbour | `NullPointerException` | Those values are used with no null check. | 51, 52 |
| Unsupported `v == -1` | `v = -1`, `adj` null | `true` | `new int[0]` succeeds and `i < -1` does not run. `adj` is not read. | 99, 101 |
| Unsupported `v <= -2` | `v = -2` | `NegativeArraySizeException` | `new int[v + 1]` is asked for a negative length. | 99 |

Every case above is also checked for two properties that hold on both sides of these boundaries: `adj` is unchanged, and a second call on a fresh copy returns the same value. The search colours a vertex before recursing (line 53, then line 54) and recurses only when `color[it] == -1` (line 52), so a cycle is not an infinite walk. The boolean cases run under a 2 second limit.

## Traversal invariant evidence

`BipartiteGraphDFSInvariantTest` uses the package-private `traversalVisitCounts` seam to count DFS entries for one start component. For A→B→C→A plus isolated D, starting at A yields `[1, 1, 1, 0]`. It also generates 128 bounded bipartite graphs using seed `450140059`; a separate BFS computes the reachable set, and every reachable vertex must have one DFS entry while every unreachable vertex has zero. The broken-guard mutant is bounded by an entry budget and must be rejected by the same exactly-once assertion.

`python3 work/R45-T014/check.py` writes each run to a fresh `run_<timestamp>_<pid>/` directory. It does not remove or overwrite earlier evidence. The run contains the command, tool versions, focused Maven output and test report, boundary and invariant case tables, mutation outcome, and results summary.
