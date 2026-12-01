package com.thealgorithms.datastructures.graphs;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;
import org.opentest4j.AssertionFailedError;

class BipartiteGraphDFSInvariantTest {

    private static final long SEED = 450_140_059L;
    private static final int RANDOM_CASES = 128;

    private ArrayList<ArrayList<Integer>> graph(int vertices, int[][] edges) {
        ArrayList<ArrayList<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < vertices; i++) {
            adj.add(new ArrayList<>());
        }
        for (int[] edge : edges) {
            adj.get(edge[0]).add(edge[1]);
            if (edge[0] != edge[1]) {
                adj.get(edge[1]).add(edge[0]);
            }
        }
        return adj;
    }

    private boolean[] reachable(ArrayList<ArrayList<Integer>> adj, int start) {
        boolean[] found = new boolean[adj.size()];
        ArrayDeque<Integer> queue = new ArrayDeque<>();
        found[start] = true;
        queue.add(start);
        while (!queue.isEmpty()) {
            int node = queue.remove();
            for (int next : adj.get(node)) {
                if (!found[next]) {
                    found[next] = true;
                    queue.add(next);
                }
            }
        }
        return found;
    }

    private void assertExactlyOnce(boolean[] reachable, int[] visits, String caseName) {
        assertEquals(reachable.length, visits.length, caseName + " vertex count");
        for (int node = 0; node < reachable.length; node++) {
            assertEquals(reachable[node] ? 1 : 0, visits[node], caseName + " node " + node);
        }
    }

    private String edgesText(ArrayList<ArrayList<Integer>> adj) {
        List<String> edges = new ArrayList<>();
        for (int node = 0; node < adj.size(); node++) {
            for (int next : adj.get(node)) {
                if (node <= next) {
                    edges.add(node + "-" + next);
                }
            }
        }
        return String.join(";", edges);
    }

    private void record(String caseName, ArrayList<ArrayList<Integer>> adj, int start, boolean[] expected, int[] actual)
        throws IOException {
        String dir = System.getenv("R45_EVIDENCE_DIR");
        if (dir == null || dir.isEmpty()) {
            return;
        }
        Path file = Paths.get(dir).resolve("invariant_cases.tsv");
        if (!Files.exists(file)) {
            Files.writeString(file, "case\tseed\tvertices\tstart\tedges\treachable\tvisits\tstatus\n", StandardCharsets.UTF_8);
        }
        String row = caseName + "\t" + SEED + "\t" + adj.size() + "\t" + start + "\t" + edgesText(adj) + "\t"
            + Arrays.toString(expected) + "\t" + Arrays.toString(actual) + "\tPASS\n";
        Files.writeString(file, row, StandardCharsets.UTF_8, StandardOpenOption.APPEND);
    }

    @Test
    void cycleFromAVisitsOnlyItsReachableComponentAndTerminates() throws IOException {
        // A, B, C form a cycle; D is isolated. Starting at A must not enter D.
        ArrayList<ArrayList<Integer>> adj = graph(4, new int[][] {{0, 1}, {1, 2}, {2, 0}});
        boolean[] expected = reachable(adj, 0);
        int[] visits = BipartiteGraphDFS.traversalVisitCounts(4, adj, 0);
        assertArrayEquals(new boolean[] {true, true, true, false}, expected);
        assertExactlyOnce(expected, visits, "cycle_A_B_C_isolated_D");
        record("cycle_A_B_C_isolated_D", adj, 0, expected, visits);
    }

    @Test
    void deterministicBoundedGraphsVisitEachReachableNodeOnce() throws IOException {
        Random random = new Random(SEED);
        for (int caseIndex = 0; caseIndex < RANDOM_CASES; caseIndex++) {
            int vertices = 2 + random.nextInt(11);
            boolean[] partition = new boolean[vertices];
            for (int node = 0; node < vertices; node++) {
                partition[node] = random.nextBoolean();
            }
            ArrayList<ArrayList<Integer>> adj = new ArrayList<>();
            for (int node = 0; node < vertices; node++) {
                adj.add(new ArrayList<>());
            }
            for (int left = 0; left < vertices; left++) {
                for (int right = left + 1; right < vertices; right++) {
                    if (partition[left] != partition[right] && random.nextInt(5) == 0) {
                        adj.get(left).add(right);
                        adj.get(right).add(left);
                    }
                }
            }
            int start = random.nextInt(vertices);
            boolean[] expected = reachable(adj, start);
            int[] visits = BipartiteGraphDFS.traversalVisitCounts(vertices, adj, start);
            String caseName = "seed_" + SEED + "_case_" + caseIndex;
            assertExactlyOnce(expected, visits, caseName);
            record(caseName, adj, start, expected, visits);
        }
    }

    private void brokenGuardMutant(
        ArrayList<ArrayList<Integer>> adj, int node, int[] visits, int budget, int[] entries
    ) {
        if (++entries[0] > budget) {
            return;
        }
        visits[node]++;
        for (int next : adj.get(node)) {
            // Deliberate mutant: recurses even when the neighbor was already visited.
            brokenGuardMutant(adj, next, visits, budget, entries);
            if (entries[0] > budget) {
                return;
            }
        }
    }

    @Test
    void exactlyOnceAssertionRejectsBrokenRecursionGuardMutation() throws IOException {
        ArrayList<ArrayList<Integer>> adj = graph(4, new int[][] {{0, 1}, {1, 2}, {2, 0}});
        boolean[] expected = reachable(adj, 0);
        int[] mutantVisits = new int[4];
        brokenGuardMutant(adj, 0, mutantVisits, 8, new int[1]);
        assertTrue(mutantVisits[0] > 1 || mutantVisits[1] > 1 || mutantVisits[2] > 1, "mutant must duplicate an entry");
        assertThrows(
            AssertionFailedError.class,
            () -> assertExactlyOnce(expected, mutantVisits, "broken_guard_mutant"),
            "the invariant assertion must reject the deliberate recursion-guard mutation"
        );
        String dir = System.getenv("R45_EVIDENCE_DIR");
        if (dir != null && !dir.isEmpty()) {
            Files.writeString(
                Paths.get(dir).resolve("mutation_result.txt"),
                "PASS: bounded broken-guard mutant produced duplicate entries " + Arrays.toString(mutantVisits)
                    + "; exactly-once assertion rejected it.\n",
                StandardCharsets.UTF_8
            );
        }
    }
}
