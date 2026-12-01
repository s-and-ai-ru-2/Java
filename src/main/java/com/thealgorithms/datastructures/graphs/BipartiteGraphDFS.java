package com.thealgorithms.datastructures.graphs;

import java.util.ArrayList;
import java.util.Arrays;

/**
 * This class provides a method to check if a given undirected graph is bipartite using Depth-First Search (DFS).
 * A bipartite graph is a graph whose vertices can be divided into two disjoint sets such that no two vertices
 * within the same set are adjacent. In other words, all edges must go between the two sets.
 *
 * The implementation leverages DFS to attempt to color the graph using two colors. If we can color the graph such
 * that no two adjacent vertices have the same color, the graph is bipartite.
 *
 * Example:
 * Input (Adjacency Matrix):
 * {{0, 1, 0, 1},
 *  {1, 0, 1, 0},
 *  {0, 1, 0, 1},
 *  {1, 0, 1, 0}}
 *
 * Output: YES (This graph is bipartite)
 *
 * Input (Adjacency Matrix):
 * {{0, 1, 1, 0},
 *  {1, 0, 1, 0},
 *  {1, 1, 0, 1},
 *  {0, 0, 1, 0}}
 *
 * Output: NO (This graph is not bipartite)
 */
public final class BipartiteGraphDFS {
    private BipartiteGraphDFS() {
    }

    /**
     * Helper method to perform DFS and check if the graph is bipartite.
     *
     * During DFS traversal, this method attempts to color each vertex in such a way
     * that no two adjacent vertices share the same color.
     *
     * @param v     Number of vertices in the graph
     * @param adj   Adjacency list of the graph where each index i contains a list of adjacent vertices
     * @param color Array to store the color assigned to each vertex (-1 indicates uncolored)
     * @param node  Current vertex being processed
     * @return      True if the graph (or component of the graph) is bipartite, otherwise false
     */
    private static boolean bipartite(int v, ArrayList<ArrayList<Integer>> adj, int[] color, int node, int[] visitCounts) {
        if (visitCounts != null) {
            visitCounts[node]++;
        }
        if (color[node] == -1) {
            color[node] = 1;
        }
        for (Integer it : adj.get(node)) {
            if (color[it] == -1) {
                color[it] = 1 - color[node];
                if (!bipartite(v, adj, color, it, visitCounts)) {
                    return false;
                }
            } else if (color[it] == color[node]) {
                return false;
            }
        }
        return true;
    }

    /**
     * Test seam that counts entries in the component reached from {@code start}.
     *
     * @param v number of vertices
     * @param adj adjacency lists
     * @param start component root
     * @return one entry count per vertex
     */
    static int[] traversalVisitCounts(int v, ArrayList<ArrayList<Integer>> adj, int start) {
        int[] color = new int[v + 1];
        Arrays.fill(color, -1);
        int[] visitCounts = new int[v];
        bipartite(v, adj, color, start, visitCounts);
        return visitCounts;
    }

    /**
     * Returns whether the undirected graph on {@code v} vertices is bipartite.
     *
     * <p>The result is {@code true} exactly when the graph has no odd-length cycle.
     * Isolated vertices do not change the result. {@code adj} is not modified; the colour
     * array is local to the call. A vertex is coloured before the search recurses into it,
     * and the search recurses only into uncoloured vertices, so every vertex is entered at
     * most once and a cycle cannot cause an infinite walk.
     *
     * <p>Contract and boundaries:
     * <ul>
     *   <li>Valid boundary: {@code v == 0} returns {@code true} and does not read {@code adj}.</li>
     *   <li>Valid boundary: {@code v == 1} with an empty neighbour list returns {@code true};
     *       the same vertex with a self-loop returns {@code false} (odd cycle of length 1).</li>
     *   <li>Valid boundary: {@code v == 2} with the single undirected edge {@code 0-1} returns
     *       {@code true}. {@code adj.size() == v} is the shortest accepted list.</li>
     *   <li>Valid interior: one non-null neighbour list for each vertex {@code 0 .. v-1},
     *       symmetric lists, neighbour ids in {@code 0 .. v-1}. A 3-cycle returns {@code false};
     *       a 4-cycle returns {@code true}; an extra isolated vertex leaves the result unchanged.</li>
     *   <li>Unsupported: {@code v == -1} returns {@code true} without reading {@code adj};
     *       {@code v <= -2} throws {@code NegativeArraySizeException}. For {@code v > 0},
     *       a null {@code adj}, a missing or null neighbour list, or a neighbour id outside
     *       {@code 0 .. v-1} is not validated. The colour array has length {@code v + 1}, so a
     *       neighbour equal to {@code v} passes the colour lookup and then fails when that index
     *       is read from {@code adj}. Asymmetric lists are outside this contract.</li>
     * </ul>
     *
     * <p>Representative result: the path {@code 0-1-2} returns {@code true}; the triangle
     * {@code 0-1-2-0} returns {@code false}.
     *
     * @param v number of vertices, labelled {@code 0 .. v-1} when {@code v > 0}
     * @param adj adjacency lists, one list per vertex in the valid domain
     * @return {@code true} when a valid-domain graph has no odd-length cycle
     */
    public static boolean isBipartite(int v, ArrayList<ArrayList<Integer>> adj) {
        int[] color = new int[v + 1];
        Arrays.fill(color, -1);
        for (int i = 0; i < v; i++) {
            if (color[i] == -1) {
                if (!bipartite(v, adj, color, i, null)) {
                    return false;
                }
            }
        }
        return true;
    }
}
