package com.thealgorithms.maths;

import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.stream.Stream;
import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

public class FindMinRecursionTest {

    @ParameterizedTest
    @MethodSource("inputStream")
    void numberTests(int expected, int[] input) {
        Assertions.assertEquals(expected, FindMinRecursion.min(input));
    }

    private static Stream<Arguments> inputStream() {
        return Stream.of(Arguments.of(5, new int[] {5, 5, 5, 5, 5}), Arguments.of(-1, new int[] {-1, 0}), Arguments.of(-10, new int[] {-10, -9, -8, -7, -6, -5, -4, -3, -2, -1}), Arguments.of(-4, new int[] {3, -2, 3, 9, -4, -4, 8}), Arguments.of(3, new int[] {3}));
    }

    @Test
    public void testFindMaxThrowsExceptionForEmptyInput() {
        assertThrows(IllegalArgumentException.class, () -> FindMinRecursion.min(new int[] {}));
    }

    // Source preconditions: FindMinRecursion.java lines 21-22 (single-element base case),
    // lines 25-30 (recursive minimum calculation), and lines 39-40 (whole-array overload).
    @Test
    void testSmallestValidInputIsRepeatableAndUnchanged() {
        int[] input = {3};
        int[] original = {3};

        Assertions.assertEquals(3, FindMinRecursion.min(input));
        Assertions.assertEquals(3, FindMinRecursion.min(input));
        Assertions.assertArrayEquals(original, input);
    }

    // Source preconditions: FindMinRecursion.java lines 25-30 (recursive calculation)
    // and lines 39-40 (whole-array overload).
    @Test
    void testOrdinaryInputIsRepeatableAndUnchanged() {
        int[] input = {8, 3, 6, 2, 9};
        int[] original = {8, 3, 6, 2, 9};

        Assertions.assertEquals(2, FindMinRecursion.min(input));
        Assertions.assertEquals(2, FindMinRecursion.min(input));
        Assertions.assertArrayEquals(original, input);
    }

    // Source preconditions: FindMinRecursion.java lines 25-30 and 39-40.
    @Test
    void testInputIsolationAfterAnotherValidInput() {
        int[] ordinaryInput = {8, 3, 6, 2, 9};
        int[] smallestInput = {3};

        Assertions.assertEquals(2, FindMinRecursion.min(ordinaryInput));
        Assertions.assertEquals(3, FindMinRecursion.min(smallestInput));
        Assertions.assertEquals(2, FindMinRecursion.min(ordinaryInput));
        Assertions.assertEquals(3, FindMinRecursion.min(smallestInput));
    }
}
