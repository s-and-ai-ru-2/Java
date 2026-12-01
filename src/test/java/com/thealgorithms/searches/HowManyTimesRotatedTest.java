package com.thealgorithms.searches;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

public class HowManyTimesRotatedTest {

    @Test
    public void testHowManyTimesRotated() {
        int[] arr1 = {5, 1, 2, 3, 4};
        assertEquals(1, HowManyTimesRotated.rotated(arr1));
        int[] arr2 = {15, 17, 2, 3, 5};
        assertEquals(2, HowManyTimesRotated.rotated(arr2));
    }

    /** An unrotated (already sorted) array should resolve to 0 rotations without hanging. */
    @Test
    @Timeout(value = 5, unit = TimeUnit.SECONDS, threadMode = Timeout.ThreadMode.SEPARATE_THREAD)
    public void testHowManyTimesRotatedOnUnrotatedArray() {
        int[] arr = {2, 5, 6, 8, 11, 12, 15, 18};
        assertEquals(0, HowManyTimesRotated.rotated(arr));
    }

    /** Arrays of size 1 and 2 should not throw ArrayIndexOutOfBoundsException. */
    @Test
    public void testHowManyTimesRotatedOnSmallArrays() {
        assertEquals(0, HowManyTimesRotated.rotated(new int[] {5}));
        assertEquals(0, HowManyTimesRotated.rotated(new int[] {1, 2}));
        assertEquals(1, HowManyTimesRotated.rotated(new int[] {2, 1}));
    }

    /**
     * Repeats the empty-array boundary with fresh arrays before and after a different valid input.
     * The empty array resolves to index 0; [15, 17, 2, 3, 5] is rotated twice from sorted order.
     */
    @Test
    public void testRepeatedCallsAreIndependent() throws IOException {
        int smallestFirst = HowManyTimesRotated.rotated(new int[] {});
        int smallestFresh = HowManyTimesRotated.rotated(new int[] {});
        int ordinaryResult = HowManyTimesRotated.rotated(new int[] {15, 17, 2, 3, 5});
        int smallestAfterOrdinary = HowManyTimesRotated.rotated(new int[] {});

        assertEquals(0, smallestFirst, "empty input");
        assertEquals(0, smallestFresh, "fresh empty input");
        assertEquals(2, ordinaryResult, "ordinary rotated input");
        assertEquals(0, smallestAfterOrdinary, "empty input after ordinary input");
        recordRepeatabilityEvidence(smallestFirst, smallestFresh, ordinaryResult, smallestAfterOrdinary);
    }

    private void recordRepeatabilityEvidence(int first, int fresh, int intervening, int after) throws IOException {
        String evidenceDir = System.getenv("R45_EVIDENCE_DIR");
        if (evidenceDir == null || evidenceDir.isEmpty()) {
            return;
        }
        Path evidenceFile = Paths.get(evidenceDir).resolve("repeatability.tsv");
        Files.writeString(
            evidenceFile,
            "input\texpected\tactual_first\tactual_fresh\tintervening_input\tintervening_expected"
                + "\tintervening_actual\tactual_after_intervening\tstatus\n"
                + "[]\t0\t" + first + "\t" + fresh + "\t[15,17,2,3,5]\t2\t" + intervening + "\t" + after
                + "\tPASS\n",
            StandardCharsets.UTF_8,
            StandardOpenOption.CREATE_NEW
        );
    }
}
