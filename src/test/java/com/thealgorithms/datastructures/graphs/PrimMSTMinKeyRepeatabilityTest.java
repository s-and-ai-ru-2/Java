package com.thealgorithms.datastructures.graphs;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class PrimMSTMinKeyRepeatabilityTest {

    @Test
    void smallestSupportedArraysCanHaveOneRemainingCandidate() {
        assertFixture(new PrimMST(), new int[] {8, 7, 6, 5, 4}, new Boolean[] {Boolean.TRUE, Boolean.TRUE, Boolean.TRUE, Boolean.TRUE, Boolean.FALSE}, 4);
    }

    @Test
    void ordinaryInputIgnoresTheSmallerAlreadySelectedKey() {
        assertOrdinary(new PrimMST());
    }

    @Test
    void sameFixtureTwiceWithFreshStateHasTheSameLiteralResult() {
        assertOrdinary(new PrimMST());
        assertOrdinary(new PrimMST());
    }

    @Test
    void anotherInputCannotAffectALaterCallOnTheSameInstance() {
        PrimMST solver = new PrimMST();
        assertOrdinary(solver);
        assertFixture(solver, new int[] {0, 8, 6, 4, 2}, new Boolean[] {Boolean.TRUE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE}, 4);
        assertOrdinary(solver);
    }

    @Test
    void equalMinimumKeysChooseTheFirstUnselectedIndex() {
        assertFixture(new PrimMST(), new int[] {4, 2, 2, 9, 8}, new Boolean[] {Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE}, 1);
    }

    @Test
    void allSelectedVerticesReturnTheExistingSentinel() {
        assertFixture(new PrimMST(), new int[] {1, 2, 3, 4, 5}, new Boolean[] {Boolean.TRUE, Boolean.TRUE, Boolean.TRUE, Boolean.TRUE, Boolean.TRUE}, -1);
    }

    @Test
    void infiniteKeysWithoutAFiniteCandidateReturnTheExistingSentinel() {
        int infinity = Integer.MAX_VALUE;
        assertFixture(new PrimMST(), new int[] {infinity, infinity, infinity, infinity, infinity}, new Boolean[] {Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE}, -1);
    }

    @Test
    void minimumIntegerKeyIsAValidCandidate() {
        assertFixture(new PrimMST(), new int[] {0, -1, Integer.MIN_VALUE, 3, 4}, new Boolean[] {Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.FALSE}, 2);
    }

    private static void assertOrdinary(PrimMST solver) {
        assertFixture(solver, new int[] {10, 3, 7, 1, 5}, new Boolean[] {Boolean.FALSE, Boolean.FALSE, Boolean.FALSE, Boolean.TRUE, Boolean.FALSE}, 1);
    }

    private static void assertFixture(PrimMST solver, int[] keys, Boolean[] included, int expected) {
        int[] beforeKeys = keys.clone();
        Boolean[] beforeIncluded = included.clone();
        assertEquals(expected, solver.minKey(keys, included), "minimum unselected index");
        assertArrayEquals(beforeKeys, keys, "keys unchanged");
        assertArrayEquals(beforeIncluded, included, "membership unchanged");
    }
}
