package com.thealgorithms.scheduling;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Reference-comparison tests for {@code FairShareScheduling.User#addWeight}.
 *
 * <p>Preconditions (checked by work/R45-T013/check.py, which prints the actual source line numbers):
 * the User constructor sets totalWeight = 0 and allocatedResources = 0, and addWeight(int) performs
 * {@code totalWeight += weight} and returns void. The only state touched is the User instance;
 * there is no static, clock or random dependency.
 *
 * <p>Expected values below are literal numbers calculated independently (plain summation done outside
 * Java, see work/R45-T013/expected_table.json). The tests never call addWeight to produce an expectation.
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

    @Test
    void smallestValidInputZeroWeight() {
        FairShareScheduling.User user = new FairShareScheduling.User("u");
        user.addWeight(0);
        assertEquals(0, user.totalWeight);
    }

    @Test
    void ordinaryInputFiveThenSeven() {
        FairShareScheduling.User user = new FairShareScheduling.User("u");
        user.addWeight(5);
        assertEquals(5, user.totalWeight);
        user.addWeight(2);
        assertEquals(7, user.totalWeight);
    }

    @Test
    void mutatesOnlyTotalWeight() {
        FairShareScheduling.User user = new FairShareScheduling.User("alice");
        user.addWeight(9);
        assertEquals("alice", user.name);
        assertEquals(0, user.allocatedResources);
        assertEquals(9, user.totalWeight);
    }

    @Test
    void tableOfTwentyNineInputsAndFreshEquivalentInputsAgree() throws IOException {
        List<String> report = new ArrayList<>();
        report.add("id\tweights\texpected\tactual_first\tactual_fresh_copy");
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
            assertEquals(expected, first.totalWeight, "case " + id);
            assertEquals(expected, second.totalWeight, "fresh copy of case " + id);
            report.add(id + "\t" + java.util.Arrays.toString(weights) + "\t" + expected + "\t" + first.totalWeight + "\t" + second.totalWeight);
            id++;
        }
        assertEquals(29, id);
        Path out = Paths.get("target", "addweight_actual.tsv");
        Files.createDirectories(out.getParent());
        Files.write(out, report);
    }
}
