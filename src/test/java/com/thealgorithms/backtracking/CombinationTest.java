package com.thealgorithms.backtracking;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

public class CombinationTest {

    @Test
    void testNegativeElement() {
        Integer[] array = {1, 2};
        assertThrows(IllegalArgumentException.class, () -> { Combination.combination(array, -1); });
    }

    @Test
    void testNoElement() {
        List<TreeSet<Integer>> result = Combination.combination(new Integer[] {1, 2}, 0);
        assertNotNull(result);
        assertEquals(0, result.size());
    }

    @Test
    void testLengthOne() {
        List<TreeSet<Integer>> result = Combination.combination(new Integer[] {1, 2}, 1);
        assertEquals(1, result.get(0).iterator().next());
        assertEquals(2, result.get(1).iterator().next());
    }

    @Test
    void testLengthTwo() {
        List<TreeSet<Integer>> result = Combination.combination(new Integer[] {1, 2}, 2);
        Integer[] arr = result.get(0).toArray(new Integer[2]);
        assertEquals(1, arr[0]);
        assertEquals(2, arr[1]);
    }

    @Test
    void testCombinationsWithStrings() {
        List<TreeSet<String>> result = Combination.combination(new String[] {"a", "b", "c"}, 2);
        assertEquals(3, result.size());
        assertTrue(result.contains(new TreeSet<>(Set.of("a", "b"))));
        assertTrue(result.contains(new TreeSet<>(Set.of("a", "c"))));
        assertTrue(result.contains(new TreeSet<>(Set.of("b", "c"))));
    }


    @Test
    void testSmallestValidInputAgainstExpectedOutput() {
        Integer[] input = {7};
        List<TreeSet<Integer>> expected = List.of(new TreeSet<>(Set.of(7)));

        assertEquals(expected, Combination.combination(input, 1));
        assertArrayEquals(new Integer[] {7}, input);
    }

    @Test
    void testOrdinaryInputAgainstExpectedOutputAndPreservesInput() {
        Integer[] input = {3, 1, 2};
        Integer[] original = input.clone();

        List<TreeSet<Integer>> expected = List.of(
            new TreeSet<>(Set.of(1, 2)),
            new TreeSet<>(Set.of(1, 3)),
            new TreeSet<>(Set.of(2, 3))
        );

        assertEquals(expected, Combination.combination(input, 2));
        assertEquals(java.util.Arrays.asList(original), java.util.Arrays.asList(input));
    }

    @Test
    void testOneHundredDeterministicGeneratedCases() {
        java.util.Random random = new java.util.Random(45034);

        for (int caseNumber = 0; caseNumber < 100; caseNumber++) {
            int length = 1 + random.nextInt(8);
            Integer[] input = new Integer[length];

            for (int i = 0; i < length; i++) {
                input[i] = i + 1;
            }

            java.util.Collections.shuffle(java.util.Arrays.asList(input), random);

            Integer[] original = input.clone();
            int combinationLength = 1 + random.nextInt(length);

            List<TreeSet<Integer>> expected = new java.util.ArrayList<>();
            int limit = 1 << length;

            for (int mask = 1; mask < limit; mask++) {
                if (Integer.bitCount(mask) == combinationLength) {
                    TreeSet<Integer> combination = new TreeSet<>();
                    for (int bit = 0; bit < length; bit++) {
                        if ((mask & (1 << bit)) != 0) {
                            combination.add(bit + 1);
                        }
                    }
                    expected.add(combination);
                }
            }

            expected.sort((first, second) -> {
                java.util.Iterator<Integer> a = first.iterator();
                java.util.Iterator<Integer> b = second.iterator();

                while (a.hasNext() && b.hasNext()) {
                    int comparison = Integer.compare(a.next(), b.next());
                    if (comparison != 0) {
                        return comparison;
                    }
                }
                return 0;
            });

            List<TreeSet<Integer>> actual = Combination.combination(input, combinationLength);

            assertEquals(expected, actual, "Generated case " + caseNumber);
            assertEquals(java.util.Arrays.asList(original), java.util.Arrays.asList(input),
                "Input changed in case " + caseNumber);

            Integer[] equivalentInput = original.clone();
            assertEquals(actual, Combination.combination(equivalentInput, combinationLength),
                "Equivalent input differed in case " + caseNumber);
        }
    }

    @Test
    void testCombinationLengthGreaterThanInputReturnsEmptyList() {
        assertTrue(Combination.combination(new Integer[] {1, 2}, 3).isEmpty());
    }

}
