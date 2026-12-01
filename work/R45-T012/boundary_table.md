# Boundary table: `Node` chain in `TortoiseHareAlgo.java` (R45-T012 / Issue #57)

Expected values are hand-computed directly from the source contract:
- Middle index = `floor(n / 2)`, 0-based (second middle for even `n`).
- `toString()` joins node values with `", "` inside `"[...]"` (for example `"[1, 2, 3]"`).

| Partition | Input (appended in order) | Expected `getMiddle()` | Expected `toString()` | Source contract (`TortoiseHareAlgo.java`) |
|---|---|---|---|---|
| Valid boundary (smallest) | `[]` (`0` nodes) | `null` | `"[]"` | Line 60 (`head == null` guard returns `null`); lines 77–87 (`toString` returns `"[]"`) |
| Valid boundary | `[7]` (`1` node) | `7` | `"[7]"` | Line 67 (`fast.next == null`, loop runs `0` times, returns index `0`) |
| Valid boundary (first even) | `[1, 2]` (`2` nodes) | `2` | `"[1, 2]"` | Line 67 (loop runs `1` time, then `fast == null`, returns index `1`) |
| Valid interior (odd) | `[1, 2, 3]` (`3` nodes) | `2` | `"[1, 2, 3]"` | Line 67 (loop runs `1` time, `fast.next == null`, returns index `1`); line 82 (`", "` separator) |
| Valid interior (even) | `[1, 2, 3, 4]` (`4` nodes) | `3` | `"[1, 2, 3, 4]"` | Line 67 (loop runs `2` times, then `fast == null`, returns index `2`) |
| Valid interior (odd) | `[10, 20, 30, 40, 50]` (`5` nodes) | `30` | `"[10, 20, 30, 40, 50]"` | Line 67 (loop runs `2` times, `fast.next == null`, returns index `2`) |
| Null-element boundary | `[null]` (`1` node) | `null` | `"[null]"` | Line 47 (`append` accepts `null` without guard; distinguishable from `[]` via `toString()`) |
| Null-element boundary | `[1, null, 3]` (`3` nodes) | `null` | `"[1, null, 3]"` | Line 47 (`append` stores `null`); line 67 returns `null` at index `1` |
| Unsupported / undefined | External `Node(E, Node<E>)` instantiation; cyclic/corrupted `next` links | `Node` constructor is `private` | N/A | Line 30 (`static final class Node<E>`); line 34 (`private Node(E value, Node<E> next)`) |
