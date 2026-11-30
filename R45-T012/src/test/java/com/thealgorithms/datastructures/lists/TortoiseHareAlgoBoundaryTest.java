package com.thealgorithms.datastructures.lists;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import org.junit.jupiter.api.Test;

/**
 * Boundary tests for {@link TortoiseHareAlgo} and its inner {@code Node} chain.
 *
 * {@code Node} has a private constructor, so it is exercised only through the
 * public API (append / getMiddle / toString). Literal inputs and hand-computed
 * expected outputs are written here; none are derived by calling the code under test.
 *
 * Preconditions (source line numbers are verified by work/R45-T012/check.py):
 *  - empty list:  getMiddle() has a `head == null` guard returning null.
 *  - middle:      slow/fast loop runs while `fast != null && fast.next != null`,
 *                 so even-length lists return the SECOND middle node.
 */
class TortoiseHareAlgoBoundaryTest {

    private static TortoiseHareAlgo<Integer> listOf(int... values) {
        TortoiseHareAlgo<Integer> list = new TortoiseHareAlgo<>();
        for (int v : values) {
            list.append(v);
        }
        return list;
    }

    // ---- valid boundary: smallest valid input (0 nodes) ----
    @Test
    void emptyList_middleIsNull() {
        assertNull(listOf().getMiddle()); // expected: null (head == null guard)
    }

    @Test
    void emptyList_toStringIsEmptyBrackets() {
        assertEquals("[]", listOf().toString());
    }

    // ---- valid boundary: 1 node ----
    @Test
    void singleNode_middleIsThatNode() {
        assertEquals(7, listOf(7).getMiddle()); // n=1 -> index 0
        assertEquals("[7]", listOf(7).toString());
    }

    // ---- valid boundary: 2 nodes (first even length) ----
    @Test
    void twoNodes_middleIsSecond() {
        assertEquals(2, listOf(1, 2).getMiddle()); // n=2 -> index 1
    }

    // ---- ordinary inputs ----
    @Test
    void threeNodes_middleIsIndexOne() {
        assertEquals(2, listOf(1, 2, 3).getMiddle()); // n=3 -> index 1
        assertEquals("[1 -> 2 -> 3]", listOf(1, 2, 3).toString());
    }

    @Test
    void fourNodes_middleIsSecondMiddle() {
        assertEquals(3, listOf(1, 2, 3, 4).getMiddle()); // n=4 -> index 2
    }

    @Test
    void fiveNodes_middleIsIndexTwo() {
        assertEquals(30, listOf(10, 20, 30, 40, 50).getMiddle()); // n=5 -> index 2
    }
}
