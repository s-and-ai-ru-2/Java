
package com.thealgorithms.sorts;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import org.junit.jupiter.api.Test;

class StrandSortTest extends SortingAlgorithmTest {

    @Override
    SortAlgorithm getSortAlgorithm() {
        return new StrandSort();
    }

    @Test
    void shouldSortUnorderedArray() {
        Integer[] input = {3, 1, 2};
        assertArrayEquals(new Integer[] {1, 2, 3},
                getSortAlgorithm().sort(input));
    }

    @Test
    void shouldSortDuplicates() {
        Integer[] input = {2, 2, 1};
        assertArrayEquals(new Integer[] {1, 2, 2},
                getSortAlgorithm().sort(input));
    }

    @Test
    void shouldHandleSortedArray() {
        Integer[] input = {1, 2, 3};
        assertArrayEquals(new Integer[] {1, 2, 3},
                getSortAlgorithm().sort(input));
    }

    @Test
    void shouldHandleReversedArray() {
        Integer[] input = {3, 2, 1};
        assertArrayEquals(new Integer[] {1, 2, 3},
                getSortAlgorithm().sort(input));
    }

    @Test
    void shouldHandleEmptyArray() {
        Integer[] input = {};
        assertArrayEquals(new Integer[] {},
                getSortAlgorithm().sort(input));
    }

    @Test
    void shouldHandleSingleElementArray() {
        Integer[] input = {5};
        assertArrayEquals(new Integer[] {5},
                getSortAlgorithm().sort(input));
    }

    @Test
    void shouldReturnOriginalArray() {
        Integer[] input = {3, 1, 2};
        assertSame(input, getSortAlgorithm().sort(input));
    }
}
