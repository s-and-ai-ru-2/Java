# Boundary table: `User#addWeight(int)` in `FairShareScheduling.java` (R45-T013 / Issue #58)

Expected values are independently computed by integer summation starting from `totalWeight = 0`.

| Partition | Input sequence | Expected `totalWeight` | Other state (`name`, `allocatedResources`) | Source contract (`FairShareScheduling.java`) |
|---|---|---|---|---|
| Valid boundary (smallest non-negative) | `[0]` | `0` | unchanged (`name`, `0`) | Line 25 (`allocatedResources = 0`), line 26 (`totalWeight = 0`), line 49 (`this.totalWeight += weight;`) |
| Valid boundary (positive side of 0) | `[1]` | `1` | unchanged | Line 48 (`void addWeight(int weight)`), line 49 (`this.totalWeight += weight;`) |
| Valid interior (ordinary single) | `[2]` .. `[20]` | `2` .. `20` | unchanged | Line 49 (`this.totalWeight += weight;`) |
| Valid interior (representative sequence) | `[3, 4]` | `7` | unchanged | Line 42–44 (representative Javadoc), line 49 (`this.totalWeight += weight;`) |
| Valid interior (multi-step sequences) | `[1,1,1]`, `[10,20]`, `[5,0,5]`, `[2,3,5,7]`, `[0,0,0]`, `[100,200,300]`, `[1,2,3,4,5,6]` | `3`, `30`, `10`, `17`, `0`, `600`, `21` | unchanged | Line 49 (`this.totalWeight += weight;` is additive across repeated calls) |
| Valid boundary (upper 32-bit `int` max) | `[2147483647]` (`Integer.MAX_VALUE`) | `2147483647` | unchanged | Line 21 (`int totalWeight;`), line 48 (`int weight`) |
| Unguarded / negative side of 0 | `[-1]`, `[5, -2]` | `-1`, `3` | unchanged | Line 49 has no non-negative guard; negative weights subtract directly from `totalWeight` |
| Unsupported / unguarded 32-bit `int` overflow | `[2147483647, 1]` | `-2147483648` (wraps) | unchanged | Line 21 & 49 (`int` two's-complement arithmetic without overflow guard) |
| Unsupported (compile-time rejected) | `null`, `double`, `String` | compile-time type error | N/A | Line 48 (`void addWeight(int weight)` primitive `int` parameter) |
