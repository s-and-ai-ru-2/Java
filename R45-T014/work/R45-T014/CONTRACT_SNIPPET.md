# Contract comment (paste above `isBipartite` in BipartiteGraphDFS.java)

```java
    /**
     * Checks whether an undirected graph is bipartite.
     *
     * Inputs: {@code v} is the number of vertices (labelled 0..v-1); {@code adj} holds one
     * neighbour list per vertex and must be symmetric (u in adj[w] iff w in adj[u]), without
     * self-loops. Behaviour for other inputs is not specified.
     * Result: true iff the graph has no odd-length cycle. Isolated vertices never affect the result.
     * Mutation: {@code adj} is not modified; the colouring array is local to the call.
     * Termination invariant: a vertex is coloured before the DFS recurses into it and the DFS only
     * recurses into uncoloured vertices, so every vertex is entered at most once and a cycle cannot
     * cause an infinite walk.
     */
```
Adjust the wording to the exact pinned source if its signature differs.
