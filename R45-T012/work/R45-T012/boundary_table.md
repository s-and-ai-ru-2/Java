# Boundary table: `Node` chain in TortoiseHareAlgo.java (R45-T012)

Expected values are hand-computed: middle index = floor(n/2), 0-based (second middle for even n).

| Class | Input (appended in order) | getMiddle() | Source contract (line # recorded by check.py in evidence.json) |
|---|---|---|---|
| Valid boundary, smallest | `[]` | `null` | `head == null` guard in getMiddle |
| Valid boundary | `[7]` | `7` | loop never advances: `fast.next == null` |
| Valid boundary | `[1,2]` | `2` | one iteration, then `fast == null` |
| Ordinary odd | `[1,2,3]` | `2` | loop condition `fast != null && fast.next != null` |
| Ordinary even | `[1,2,3,4]` | `3` | same; second middle |
| Ordinary odd | `[10,20,30,40,50]` | `30` | same |
| Unsupported / undefined | `null` element values; `Node` construction from outside the class | not asserted | source leaves undefined; no rejection rule added |
