package com.thealgorithms.scheduling;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.util.Arrays;
import org.junit.jupiter.api.Test;

/**
 * Reference-comparison and boundary tests for {@code FairShareScheduling.User#addWeight}.
 *
 * <p>Preconditions (source line numbers verified by {@code work/R45-T013/check.py}):
 * <ul>
 *   <li>{@code User(String name)} initializes {@code allocatedResources = 0} and {@code totalWeight = 0}.</li>
 *   <li>{@code addWeight(int weight)} performs unchecked 32-bit {@code this.totalWeight += weight} and returns {@code void}.</li>
 *   <li>Only {@code totalWeight} on the target {@code User} instance is modified; there is no external state.</li>
 * </ul>
 *
 * <p>Expected values below are literal numbers calculated independently (plain summation outside
 * the code under test); {@code addWeight} is never called to produce an expectation.
 */
class FairShareSchedulingAddWeightReferenceTest {

    // {weights applied in order to a fresh user, expected totalWeight}
    private static final Object[][] TABLE = {
        {new int[] {0}, 0},
        {new int[] {1}, 1},
        {new int[] {2}, 2},
        {new int[] {3}, 3},
        {new int[] {4}, 4},
        {new int[] {5}, 5},
        {new int[] {6}, 6},
        {new int[] {7}, 7},
        {new int[] {8}, 8},
        {new int[] {9}, 9},
        {new int[] {10}, 10},
        {new int[] {11}, 11},
        {new int[] {12}, 12},
        {new int[] {13}, 13},
        {new int[] {14}, 14},
        {new int[] {15}, 15},
        {new int[] {16}, 16},
        {new int[] {17}, 17},
        {new int[] {18}, 18},
        {new int[] {19}, 19},
        {new int[] {20}, 20},
        {new int[] {3, 4}, 7},
        {new int[] {1, 1, 1}, 3},
        {new int[] {10, 20}, 30},
        {new int[] {5, 0, 5}, 10},
        {new int[] {2, 3, 5, 7}, 17},
        {new int[] {0, 0, 0}, 0},
        {new int[] {100, 200, 300}, 600},
        {new int[] {1, 2, 3, 4, 5, 6}, 21}
    };

    private static void record(
        String category,
        String caseName,
        String weights,
        int expected,
        int actualFirst,
        int actualFreshCopy
    ) throws IOException {
        String dir = System.getenv("R45_EVIDENCE_DIR");
        if (dir == null || dir.isEmpty()) {
            return;
        }
        Path file = Paths.get(dir).resolve("evidence_cases.tsv");
        if (!Files.exists(file)) {
            Files.writeString(
                file,
                "category\tcase\tweights\texpected\tactual_first\tactual_fresh_copy\tstatus\n",
                StandardCharsets.UTF_8
            );
        }
        boolean ok = expected == actualFirst && expected == actualFreshCopy;
        String row = String.join(
            "\t",
            category,
            caseName,
            weights,
            String.valueOf(expected),
            String.valueOf(actualFirst),
            String.valueOf(actualFreshCopy),
            ok ? "PASS" : "FAIL"
        ) + "\n";
        Files.writeString(file, row, StandardCharsets.UTF_8, StandardOpenOption.APPEND);
    }

    @Test
    void smallestNonNegativeBoundaryZeroWeight() throws IOException {
        FairShareScheduling.User user = new FairShareScheduling.User("u");
        user.addWeight(0);
        record("valid_boundary_zero", "zero_weight", "[0]", 0, user.totalWeight, user.totalWeight);
        assertEquals(0, user.totalWeight);
    }

    @Test
    void positiveSideOfZeroBoundaryOneWeight() throws IOException {
        FairShareScheduling.User user = new FairShareScheduling.User("u");
        user.addWeight(1);
        record("valid_boundary_positive", "unit_weight", "[1]", 1, user.totalWeight, user.totalWeight);
        assertEquals(1, user.totalWeight);
    }

    @Test
    void negativeSideOfZeroBoundaryIsUnchecked() throws IOException {
        FairShareScheduling.User user = new FairShareScheduling.User("u");
        user.addWeight(-1);
        record("unconstrained_negative", "negative_one_from_zero", "[-1]", -1, user.totalWeight, user.totalWeight);
        assertEquals(-1, user.totalWeight);

        FairShareScheduling.User offset = new FairShareScheduling.User("u2");
        offset.addWeight(5);
        offset.addWeight(-2);
        record("unconstrained_negative", "five_then_negative_two", "[5, -2]", 3, offset.totalWeight, offset.totalWeight);
        assertEquals(3, offset.totalWeight);
    }

    @Test
    void intMaxBoundaryAndUncheckedOverflowWrapAround() throws IOException {
        FairShareScheduling.User atMax = new FairShareScheduling.User("max");
        atMax.addWeight(Integer.MAX_VALUE);
        record(
            "valid_boundary_int_max",
            "int_max_weight",
            "[2147483647]",
            2147483647,
            atMax.totalWeight,
            atMax.totalWeight
        );
        assertEquals(2147483647, atMax.totalWeight);

        FairShareScheduling.User wrapped = new FairShareScheduling.User("wrap");
        wrapped.addWeight(Integer.MAX_VALUE);
        wrapped.addWeight(1);
        record(
            "unsupported_int_overflow",
            "int_max_plus_one",
            "[2147483647, 1]",
            -2147483648,
            wrapped.totalWeight,
            wrapped.totalWeight
        );
        assertEquals(-2147483648, wrapped.totalWeight);
    }

    @Test
    void ordinaryInputThreeThenFourMatchesRepresentativeExample() throws IOException {
        FairShareScheduling.User user = new FairShareScheduling.User("u");
        user.addWeight(3);
        assertEquals(3, user.totalWeight);
        user.addWeight(4);
        record("ordinary_representative", "three_then_four", "[3, 4]", 7, user.totalWeight, user.totalWeight);
        assertEquals(7, user.totalWeight);
    }

    @Test
    void mutatesOnlyTotalWeightLeavingNameAndAllocatedResourcesUntouched() {
        FairShareScheduling.User user = new FairShareScheduling.User("alice");
        user.addWeight(9);
        assertEquals("alice", user.name);
        assertEquals(0, user.allocatedResources);
        assertEquals(9, user.totalWeight);
    }

    @Test
    void tableOfTwentyNineInputsAndFreshEquivalentInputsAgree() throws IOException {
        int id = 0;
        for (Object[] row : TABLE) {
            int[] weights = (int[]) row[0];
            int expected = (Integer) row[1];
            FairShareScheduling.User first = new FairShareScheduling.User("a");
            FairShareScheduling.User second = new FairShareScheduling.User("a");
            for (int w : weights) {
                first.addWeight(w);
                second.addWeight(w);
            }
            record(
                "reference_table",
                "table_case_" + id,
                Arrays.toString(weights),
                expected,
                first.totalWeight,
                second.totalWeight
            );
            assertEquals(expected, first.totalWeight, "case " + id);
            assertEquals(expected, second.totalWeight, "fresh copy of case " + id);
            id++;
        }
        assertEquals(29, id);
    }
}
