package com.thealgorithms.greedyalgorithms;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Random;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

class ActivitySelectionInvariantTest {

    @Test
    void smallestSupportedInputSelectsItsOnlyActivity() {
        assertFixture(new int[] {1}, new int[] {2}, List.of(0));
    }

    @Test
    void ordinaryUnsortedInputReturnsOriginalIndicesInSelectionOrder() {
        assertFixture(new int[] {5, 1, 3, 2, 8}, new int[] {7, 2, 5, 4, 9}, List.of(1, 3, 0, 4));
    }

    @Test
    void touchingEndpointsAndTiedFinishTimesHaveExplicitResults() {
        assertFixture(new int[] {0, 1}, new int[] {1, 2}, List.of(0, 1));
        assertFixture(new int[] {0, 0, 2}, new int[] {2, 2, 3}, List.of(0, 2));
    }

    @ParameterizedTest(name = "seed 2601010424 generated case {index}")
    @MethodSource("boundedCases")
    void agreesWithExhaustiveSubsetSelection(int[] starts, int[] ends) {
        assertFixture(starts, ends, exhaustiveExpected(starts, ends));
    }

    // Pinned ActivitySelection.java:28,39-40,51 require nonnull, nonempty arrays
    // with an end for each start. Lines 18-20 define nonoverlapping activities.
    // Positive durations avoid relying on unspecified zero/negative-duration behavior.
    static Stream<Arguments> boundedCases() {
        Random random = new Random(2601010424L);
        Stream.Builder<Arguments> cases = Stream.builder();
        for (int sample = 0; sample < 128; sample++) {
            int size = 1 + random.nextInt(8);
            int[] starts = new int[size];
            int[] ends = new int[size];
            for (int i = 0; i < size; i++) {
                starts[i] = random.nextInt(20) - 4;
                ends[i] = starts[i] + 1 + random.nextInt(6);
            }
            cases.add(Arguments.of(starts, ends));
        }
        return cases.build();
    }

    private static void assertFixture(int[] starts, int[] ends, List<Integer> expected) {
        int[] originalStarts = starts.clone();
        int[] originalEnds = ends.clone();
        ArrayList<Integer> actual = ActivitySelection.activitySelection(starts, ends);
        assertEquals(ArrayList.class, actual.getClass(), "output type");
        assertEquals(expected, actual, "selected original indices and order");
        assertArrayEquals(originalStarts, starts, "start times unchanged");
        assertArrayEquals(originalEnds, ends, "end times unchanged");
        ArrayList<Integer> repeated = ActivitySelection.activitySelection(originalStarts.clone(), originalEnds.clone());
        assertEquals(expected, repeated, "fresh equivalent input");
        assertNotSame(actual, repeated, "independent output lists");
    }

    // Enumerate ALL subsets, choosing a maximum compatible subset. This does not
    // use greedy selection. Ties use lexicographic (finish time, original index)
    // order to model the documented finish ordering and the source's stable sort.
    private static List<Integer> exhaustiveExpected(int[] starts, int[] ends) {
        Comparator<Integer> finishOrder = Comparator.<Integer>comparingInt(i -> ends[i]).thenComparingInt(i -> i);
        List<Integer> best = List.of();
        for (int mask = 1; mask < (1 << starts.length); mask++) {
            List<Integer> candidate = new ArrayList<>();
            for (int i = 0; i < starts.length; i++) {
                if ((mask & (1 << i)) != 0) {
                    candidate.add(i);
                }
            }
            candidate.sort(finishOrder);
            boolean compatible = true;
            for (int i = 1; i < candidate.size(); i++) {
                if (starts[candidate.get(i)] < ends[candidate.get(i - 1)]) {
                    compatible = false;
                    break;
                }
            }
            if (compatible && (candidate.size() > best.size() || (candidate.size() == best.size() && earlier(candidate, best, finishOrder)))) {
                best = candidate;
            }
        }
        return best;
    }

    private static boolean earlier(List<Integer> candidate, List<Integer> best, Comparator<Integer> order) {
        for (int i = 0; i < candidate.size(); i++) {
            int comparison = order.compare(candidate.get(i), best.get(i));
            if (comparison != 0) {
                return comparison < 0;
            }
        }
        return false;
    }
}
