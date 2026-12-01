package com.thealgorithms.datastructures.graphs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.time.Duration;
import java.util.ArrayList;
import org.junit.jupiter.api.Test;

/**
 * Boundary regression tests for {@link BipartiteGraphDFS#isBipartite}.
 *
 * <p>Boolean expectations were calculated by hand from the odd-cycle rule before comparing them
 * with the class under test. {@code work/R45-T014/check.py} recomputes those expectations with an
 * independent BFS colouring and checks the recorded actual values.
 */
class BipartiteGraphDFSBoundaryTest {

    private static final Duration LIMIT = Duration.ofSeconds(2);

    private ArrayList<ArrayList<Integer>> undirected(int vertices, int[][] edges) {
        ArrayList<ArrayList<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < vertices; i++) {
            adj.add(new ArrayList<>());
        }
        for (int[] edge : edges) {
            int from = edge[0];
            int to = edge[1];
            if (from == to) {
                adj.get(from).add(to);
            } else {
                adj.get(from).add(to);
                adj.get(to).add(from);
            }
        }
        return adj;
    }

    private ArrayList<ArrayList<Integer>> copyOf(ArrayList<ArrayList<Integer>> adj) {
        if (adj == null) {
            return null;
        }
        ArrayList<ArrayList<Integer>> copy = new ArrayList<>();
        for (ArrayList<Integer> row : adj) {
            if (row == null) {
                copy.add(null);
            } else {
                copy.add(new ArrayList<>(row));
            }
        }
        return copy;
    }

    private String adjJson(ArrayList<ArrayList<Integer>> adj) {
        if (adj == null) {
            return "null";
        }
        StringBuilder builder = new StringBuilder();
        builder.append('[');
        for (int i = 0; i < adj.size(); i++) {
            if (i > 0) {
                builder.append(',');
            }
            ArrayList<Integer> row = adj.get(i);
            if (row == null) {
                builder.append("null");
                continue;
            }
            builder.append('[');
            for (int j = 0; j < row.size(); j++) {
                if (j > 0) {
                    builder.append(',');
                }
                Integer neighbour = row.get(j);
                builder.append(neighbour == null ? "null" : neighbour.toString());
            }
            builder.append(']');
        }
        builder.append(']');
        return builder.toString();
    }

    private String call(int vertices, ArrayList<ArrayList<Integer>> adj) {
        try {
            boolean value = assertTimeoutPreemptively(LIMIT, () -> BipartiteGraphDFS.isBipartite(vertices, adj));
            return Boolean.toString(value);
        } catch (Throwable ex) {
            return ex.getClass().getSimpleName();
        }
    }

    private void record(
        String category,
        String caseName,
        int vertices,
        String edges,
        String adj,
        String adjAfter,
        String expected,
        String actualFirst,
        String actualFresh
    ) throws IOException {
        String dir = System.getenv("R45_EVIDENCE_DIR");
        if (dir == null || dir.isEmpty()) {
            return;
        }
        Path file = Paths.get(dir).resolve("evidence_cases.tsv");
        if (!Files.exists(file)) {
            Files.writeString(
                file,
                "category\tcase\tv\tedges\tadj\tadj_after\texpected\tactual_first\tactual_fresh\tstatus\n",
                StandardCharsets.UTF_8
            );
        }
        boolean ok = expected.equals(actualFirst) && expected.equals(actualFresh) && adj.equals(adjAfter);
        String row = String.join(
            "\t",
            category,
            caseName,
            String.valueOf(vertices),
            edges,
            adj,
            adjAfter,
            expected,
            actualFirst,
            actualFresh,
            ok ? "PASS" : "FAIL"
        ) + "\n";
        Files.writeString(file, row, StandardCharsets.UTF_8, StandardOpenOption.APPEND);
    }

    private void check(
        String category,
        String caseName,
        int vertices,
        String edges,
        ArrayList<ArrayList<Integer>> adj,
        String expected
    ) throws IOException {
        String before = adjJson(adj);
        String first = call(vertices, adj);
        String after = adjJson(adj);
        String fresh = call(vertices, copyOf(adj));
        record(category, caseName, vertices, edges, before, after, expected, first, fresh);
        assertEquals(before, after, caseName + " must not modify adj");
        assertEquals(expected, first, caseName);
        assertEquals(expected, fresh, caseName + " fresh copy");
    }

    @Test
    void emptyGraphBoundaryDoesNotReadAdjacency() throws IOException {
        check("valid_boundary_empty", "zero_vertices_null_adj", 0, "", null, "true");
        ArrayList<ArrayList<Integer>> empty = new ArrayList<>();
        check("valid_boundary_empty", "zero_vertices_empty_adj", 0, "", empty, "true");
    }

    @Test
    void singleVertexAndSelfLoopAreOppositeSides() throws IOException {
        check("valid_boundary_single", "single_vertex_no_edges", 1, "", undirected(1, new int[][] {}), "true");
        check("valid_boundary_self_loop", "single_vertex_self_loop", 1, "0-0", undirected(1, new int[][] {{0, 0}}), "false");
    }

    @Test
    void oneEdgeAndAdjacencyLengthBoundaries() throws IOException {
        check("valid_boundary_one_edge", "single_undirected_edge", 2, "0-1", undirected(2, new int[][] {{0, 1}}), "true");

        ArrayList<ArrayList<Integer>> extra = undirected(2, new int[][] {{0, 1}});
        extra.add(new ArrayList<>());
        check("valid_boundary_extra_list", "one_edge_plus_unread_list", 2, "0-1", extra, "true");

        ArrayList<ArrayList<Integer>> shortAdj = new ArrayList<>();
        shortAdj.add(new ArrayList<>());
        check("unsupported_short_adj", "two_vertices_one_list", 2, "", shortAdj, "IndexOutOfBoundsException");

        ArrayList<ArrayList<Integer>> neighbourHigh = new ArrayList<>();
        ArrayList<Integer> highRow = new ArrayList<>();
        highRow.add(2);
        neighbourHigh.add(highRow);
        neighbourHigh.add(new ArrayList<>());
        check("unsupported_neighbour_high", "neighbour_equal_to_v", 2, "", neighbourHigh, "IndexOutOfBoundsException");
    }

    @Test
    void pathTriangleIsolatedVerticesAndCycles() throws IOException {
        int[][] path = {{0, 1}, {1, 2}};
        int[][] triangle = {{0, 1}, {1, 2}, {2, 0}};
        check("valid_interior_path", "path_0_1_2", 3, "0-1;1-2", undirected(3, path), "true");
        check("valid_interior_triangle", "triangle_0_1_2", 3, "0-1;1-2;2-0", undirected(3, triangle), "false");
        check("valid_boundary_isolated", "path_plus_isolated", 4, "0-1;1-2", undirected(4, path), "true");
        check("valid_boundary_isolated", "triangle_plus_isolated", 4, "0-1;1-2;2-0", undirected(4, triangle), "false");
        check(
            "valid_interior_even_cycle",
            "cycle_4",
            4,
            "0-1;1-2;2-3;3-0",
            undirected(4, new int[][] {{0, 1}, {1, 2}, {2, 3}, {3, 0}}),
            "true"
        );
        check(
            "valid_interior_disconnected",
            "two_disjoint_edges",
            4,
            "0-1;2-3",
            undirected(4, new int[][] {{0, 1}, {2, 3}}),
            "true"
        );
        check(
            "valid_interior_disconnected",
            "edge_plus_triangle",
            5,
            "0-1;2-3;3-4;4-2",
            undirected(5, new int[][] {{0, 1}, {2, 3}, {3, 4}, {4, 2}}),
            "false"
        );
        check(
            "valid_interior_complete",
            "k2_2",
            4,
            "0-2;0-3;1-2;1-3",
            undirected(4, new int[][] {{0, 2}, {0, 3}, {1, 2}, {1, 3}}),
            "true"
        );
        check(
            "valid_interior_class_example",
            "class_javadoc_odd_example",
            4,
            "0-1;0-2;1-2;2-3",
            undirected(4, new int[][] {{0, 1}, {0, 2}, {1, 2}, {2, 3}}),
            "false"
        );
    }

    @Test
    void asymmetricDirectedTriangleIsOutsideTheContract() throws IOException {
        ArrayList<ArrayList<Integer>> adj = undirected(4, new int[][] {});
        adj.get(0).add(1);
        adj.get(1).add(2);
        adj.get(2).add(0);
        check("outside_symmetry", "directed_triangle_plus_isolated", 4, "0>1;1>2;2>0", adj, "false");
        assertTrue(adj.get(3).isEmpty(), "isolated vertex 3 stays empty");
    }

    @Test
    void unsupportedNullsAndNegativeVertexCount() throws IOException {
        check("unsupported_null_adj", "null_adj_one_vertex", 1, "", null, "NullPointerException");

        ArrayList<ArrayList<Integer>> nullRow = new ArrayList<>();
        nullRow.add(null);
        check("unsupported_null_list", "null_neighbour_list", 1, "", nullRow, "NullPointerException");

        ArrayList<Integer> nullNeighbour = new ArrayList<>();
        nullNeighbour.add(null);
        ArrayList<ArrayList<Integer>> nullElement = new ArrayList<>();
        nullElement.add(nullNeighbour);
        check("unsupported_null_neighbour", "null_neighbour_id", 1, "", nullElement, "NullPointerException");

        ArrayList<Integer> negativeNeighbour = new ArrayList<>();
        negativeNeighbour.add(-1);
        ArrayList<ArrayList<Integer>> negativeAdj = new ArrayList<>();
        negativeAdj.add(negativeNeighbour);
        check("unsupported_neighbour_low", "neighbour_minus_one", 1, "", negativeAdj, "ArrayIndexOutOfBoundsException");

        check("unsupported_negative_v", "vertex_count_minus_one", -1, "", null, "true");
        check("unsupported_negative_v", "vertex_count_minus_two", -2, "", null, "NegativeArraySizeException");
    }
}
