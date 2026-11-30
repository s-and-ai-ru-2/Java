package com.thealgorithms.datastructures.graphs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.time.Duration;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

/**
 * Invariant / property checks for {@link BipartiteGraphDFS#isBipartite(int, ArrayList)}.
 *
 * Observable contract (the class exposes no traversal list, so these are the
 * observable consequences of "each vertex is entered once, a cycle cannot loop forever,
 * an unreachable vertex does not influence the component being explored"):
 * 1. the call terminates, also on a cycle;
 * 2. the result equals the mathematical answer (no odd cycle) for an undirected graph;
 * 3. adding an isolated vertex never changes the result;
 * 4. the input adjacency lists are not modified;
 * 5. repeated calls on the same input give the same result (no hidden state).
 *
 * Input domain used by the generator: undirected graph, vertices 0..v-1,
 * symmetric adjacency lists, no self-loops, no duplicate edges, 1 <= v <= 8.
 */
class BipartiteGraphDFSInvariantTest {

    private static final long SEED = 20261130L;
    private static final int CASES = 150;
    private static final int MAX_VERTICES = 8;
    private static final double[] DENSITIES = {0.10, 0.25, 0.50};
    private static final Duration LIMIT = Duration.ofSeconds(2);

    // Fixture vertices: A->0, B->1, C->2, D->3
    private static final int A = 0;
    private static final int B = 1;
    private static final int C = 2;
    private static final int D = 3;

    private static ArrayList<ArrayList<Integer>> emptyGraph(int v) {
        ArrayList<ArrayList<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < v; i++) {
            adj.add(new ArrayList<>());
        }
        return adj;
    }

    private static ArrayList<ArrayList<Integer>> undirected(int v, List<int[]> edges) {
        ArrayList<ArrayList<Integer>> adj = emptyGraph(v);
        for (int[] e : edges) {
            adj.get(e[0]).add(e[1]);
            adj.get(e[1]).add(e[0]);
        }
        return adj;
    }

    private static List<int[]> edges(int[]... pairs) {
        return new ArrayList<>(Arrays.asList(pairs));
    }

    private static boolean run(int v, ArrayList<ArrayList<Integer>> adj) {
        return assertTimeoutPreemptively(LIMIT, () -> BipartiteGraphDFS.isBipartite(v, adj));
    }

    /** Independent oracle: iterative BFS two-colouring, shares no code with the implementation. */
    private static boolean oracleBipartite(int v, List<int[]> edgeList) {
        List<List<Integer>> g = new ArrayList<>();
        for (int i = 0; i < v; i++) {
            g.add(new ArrayList<>());
        }
        for (int[] e : edgeList) {
            g.get(e[0]).add(e[1]);
            g.get(e[1]).add(e[0]);
        }
        int[] col = new int[v];
        Arrays.fill(col, -1);
        for (int s = 0; s < v; s++) {
            if (col[s] != -1) {
                continue;
            }
            col[s] = 0;
            ArrayDeque<Integer> queue = new ArrayDeque<>();
            queue.add(s);
            while (!queue.isEmpty()) {
                int u = queue.poll();
                for (int w : g.get(u)) {
                    if (col[w] == -1) {
                        col[w] = 1 - col[u];
                        queue.add(w);
                    } else if (col[w] == col[u]) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    private static String edgesToString(List<int[]> edgeList) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < edgeList.size(); i++) {
            if (i > 0) {
                sb.append(';');
            }
            sb.append(edgeList.get(i)[0]).append('-').append(edgeList.get(i)[1]);
        }
        return sb.toString();
    }

    private static Path evidenceDir() {
        String dir = System.getenv("R45_EVIDENCE_DIR");
        return dir == null || dir.isEmpty() ? null : Paths.get(dir);
    }

    private static void record(String name, boolean expected, boolean actual) throws IOException {
        Path dir = evidenceDir();
        if (dir == null) {
            return;
        }
        String line = name + "," + expected + "," + actual + "," + (expected == actual ? "PASS" : "FAIL") + "\n";
        Path file = dir.resolve("evidence_fixture.csv");
        if (!Files.exists(file)) {
            Files.write(file, "check,expected,actual,status\n".getBytes(StandardCharsets.UTF_8));
        }
        Files.write(file, line.getBytes(StandardCharsets.UTF_8), StandardOpenOption.APPEND);
    }

    // ---- Readable small fixture: A->B, B->C, C->A, isolated D, start at A ----

    @Test
    void cycleWithIsolatedVertexTerminatesAndIsNotBipartite() throws IOException {
        // Undirected form of the fixture (the documented domain): triangle A-B-C plus isolated D.
        // Expected (calculated by hand): a 3-cycle is an odd cycle, so NOT bipartite -> false.
        ArrayList<ArrayList<Integer>> adj = undirected(4, edges(new int[] {A, B}, new int[] {B, C}, new int[] {C, A}));
        boolean actual = run(4, adj);
        record("undirected_triangle_plus_isolated_D", false, actual);
        assertFalse(actual, "triangle + isolated D: expected false, actual " + actual);
        assertTrue(adj.get(D).isEmpty(), "isolated D must stay without neighbours");
    }

    @Test
    void literalDirectedFixtureTerminates() throws IOException {
        // Literal one-directional lists: A:[B], B:[C], C:[A], D:[].
        // Hand trace from A: colour A=1, B=0, C=1, then C sees A with the same colour 1 -> false.
        // The cycle is closed after visiting each of A, B, C exactly once; D is never reached.
        ArrayList<ArrayList<Integer>> adj = emptyGraph(4);
        adj.get(A).add(B);
        adj.get(B).add(C);
        adj.get(C).add(A);
        boolean actual = run(4, adj);
        record("literal_directed_A_B_C_A_plus_isolated_D", false, actual);
        assertFalse(actual, "literal directed cycle: expected false, actual " + actual);
    }

    @Test
    void isolatedVertexNeverChangesResult() throws IOException {
        List<int[]> path = edges(new int[] {A, B}, new int[] {B, C});
        List<int[]> triangle = edges(new int[] {A, B}, new int[] {B, C}, new int[] {C, A});

        boolean pathAlone = run(3, undirected(3, path));
        boolean pathWithD = run(4, undirected(4, path));
        boolean triangleAlone = run(3, undirected(3, triangle));
        boolean triangleWithD = run(4, undirected(4, triangle));

        record("path_A_B_C_alone", true, pathAlone);
        record("path_A_B_C_plus_D", true, pathWithD);
        record("triangle_alone", false, triangleAlone);
        record("triangle_plus_D", false, triangleWithD);

        assertTrue(pathAlone, "path alone: expected true, actual " + pathAlone);
        assertTrue(pathWithD, "path + isolated D: expected true, actual " + pathWithD);
        assertFalse(triangleAlone, "triangle alone: expected false, actual " + triangleAlone);
        assertFalse(triangleWithD, "triangle + isolated D: expected false, actual " + triangleWithD);
    }

    @Test
    void smallestInputSingleVertexIsBipartite() throws IOException {
        boolean actual = run(1, emptyGraph(1));
        record("single_vertex_no_edges", true, actual);
        assertTrue(actual, "single vertex: expected true, actual " + actual);
    }

    @Test
    void inputAdjacencyIsNotMutatedAndCallsAreRepeatable() {
        ArrayList<ArrayList<Integer>> adj = undirected(4, edges(new int[] {A, B}, new int[] {B, C}, new int[] {C, A}));
        String before = adj.toString();
        boolean first = run(4, adj);
        boolean second = run(4, adj);
        assertEquals("[[1, 2], [0, 2], [1, 0], []]", before, "fixture adjacency literal");
        assertEquals(before, adj.toString(), "adjacency lists must not be modified");
        assertEquals(first, second, "repeated call must give the same result");
    }

    // ---- Seeded property test: 150 bounded valid cases ----

    @Test
    void seededCasesAgreeWithIndependentOracle() throws IOException {
        Random rnd = new Random(SEED);
        StringBuilder csv = new StringBuilder("case,seed,vertices,edges,expected,actual,status\n");
        List<String> mismatches = new ArrayList<>();

        for (int c = 0; c < CASES; c++) {
            int v = 1 + rnd.nextInt(MAX_VERTICES);
            boolean bipartiteByConstruction = c % 2 == 1;
            int[] side = new int[v];
            for (int i = 0; i < v; i++) {
                side[i] = rnd.nextInt(2);
            }
            double density = DENSITIES[rnd.nextInt(DENSITIES.length)];
            List<int[]> edgeList = new ArrayList<>();
            for (int i = 0; i < v; i++) {
                for (int j = i + 1; j < v; j++) {
                    boolean pick = rnd.nextDouble() < density;
                    if (pick && (!bipartiteByConstruction || side[i] != side[j])) {
                        edgeList.add(new int[] {i, j});
                    }
                }
            }

            boolean expected = oracleBipartite(v, edgeList);
            if (bipartiteByConstruction) {
                assertTrue(expected, "oracle sanity: graph built across two sides must be bipartite, case " + c);
            }

            ArrayList<ArrayList<Integer>> adj = undirected(v, edgeList);
            String before = adj.toString();
            boolean actual = run(v, adj);
            boolean again = run(v, adj);

            boolean ok = expected == actual && actual == again && before.equals(adj.toString());
            csv.append(c).append(',').append(SEED).append(',').append(v).append(',').append(edgesToString(edgeList))
                .append(',').append(expected).append(',').append(actual).append(',').append(ok ? "PASS" : "FAIL").append('\n');
            if (!ok) {
                mismatches.add("case " + c + " seed " + SEED + " v=" + v + " edges=" + edgesToString(edgeList)
                    + " expected=" + expected + " actual=" + actual + " repeat=" + again);
            }
        }

        Path dir = evidenceDir();
        if (dir != null) {
            Files.write(dir.resolve("evidence_cases.csv"), csv.toString().getBytes(StandardCharsets.UTF_8));
        }
        if (!mismatches.isEmpty()) {
            fail(mismatches.size() + " of " + CASES + " cases failed; first: " + mismatches.get(0));
        }
    }
}
