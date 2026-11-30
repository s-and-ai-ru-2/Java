package com.thealgorithms.searches;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.time.Duration;
import java.util.Arrays;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;

/**
 * Controlled-state tests for {@link HowManyTimesRotated}.
 *
 * Observable dependencies (see work/R45-T015/preconditions.csv, written by check.py with the real line numbers):
 * - rotated(int[]): none. No time, randomness, network, file, static field or UI; it only reads its argument.
 * - main(String[]): reads System.in (Scanner) and writes System.out; both are replaced and restored here.
 *
 * Literal fixtures and hand-calculated expected values (the result is the index of the minimum element, see the
 * "Logic" comment in the source):
 * [3,1,2]                  -> 1  (P3: smallest array with an interior minimum; min 1 at index 1)
 * [11,12,15,18,2,5,6,8]    -> 4  (min 2 at index 4)
 * [6,7,1,2,3,4,5]          -> 2  (min 1 at index 2)
 *
 * The three defect tests at the bottom only run when R45_RUN_DEFECTS=1 (check.py does that in a separate step).
 */
class HowManyTimesRotatedIsolationTest {

    private static final Duration LIMIT = Duration.ofSeconds(2);

    private static int[] smallest() {
        return new int[] {3, 1, 2};
    }

    private static int[] ordinary() {
        return new int[] {11, 12, 15, 18, 2, 5, 6, 8};
    }

    private static int[] other() {
        return new int[] {6, 7, 1, 2, 3, 4, 5};
    }

    private static int rotatedTimed(int[] a) {
        return assertTimeoutPreemptively(LIMIT, () -> HowManyTimesRotated.rotated(a));
    }

    private static void record(String check, String input, int expected, Object actual) throws IOException {
        String dir = System.getenv("R45_EVIDENCE_DIR");
        if (dir == null || dir.isEmpty()) {
            return;
        }
        Path file = Paths.get(dir).resolve("evidence_fixture.csv");
        if (!Files.exists(file)) {
            Files.write(file, "check,input,expected,actual,status\n".getBytes(StandardCharsets.UTF_8));
        }
        String status = String.valueOf(expected).equals(String.valueOf(actual)) ? "PASS" : "FAIL";
        String line = check + ",\"" + input + "\"," + expected + "," + actual + "," + status + "\n";
        Files.write(file, line.getBytes(StandardCharsets.UTF_8), StandardOpenOption.APPEND);
    }

    private static String runMain(String stdin) throws IOException {
        InputStream oldIn = System.in;
        PrintStream oldOut = System.out;
        ByteArrayOutputStream buffer = new ByteArrayOutputStream();
        try {
            System.setIn(new ByteArrayInputStream(stdin.getBytes(StandardCharsets.UTF_8)));
            System.setOut(new PrintStream(buffer, true, StandardCharsets.UTF_8));
            HowManyTimesRotated.main(new String[0]);
        } finally {
            System.setIn(oldIn);
            System.setOut(oldOut);
        }
        return new String(buffer.toByteArray(), StandardCharsets.UTF_8).replace("\r\n", "\n").trim();
    }

    @Test
    void smallestValidInputReturnsIndexOne() throws IOException {
        int actual = rotatedTimed(smallest());
        record("smallest_valid_[3,1,2]", Arrays.toString(smallest()), 1, actual);
        assertEquals(1, actual, "P3 smallest valid input [3,1,2]: expected 1, actual " + actual);
    }

    @Test
    void ordinaryInputReturnsIndexFour() throws IOException {
        int actual = rotatedTimed(ordinary());
        record("ordinary_[11,12,15,18,2,5,6,8]", Arrays.toString(ordinary()), 4, actual);
        assertEquals(4, actual, "ordinary input: expected 4, actual " + actual);
    }

    @Test
    void earlierCallsCannotChangeLaterResult() throws IOException {
        // Same fixture twice on fresh copies, then another valid input, then the fixture again.
        int first = rotatedTimed(ordinary());
        int second = rotatedTimed(ordinary());
        int between = rotatedTimed(other());
        int third = rotatedTimed(ordinary());
        record("repeat_run_1", Arrays.toString(ordinary()), 4, first);
        record("repeat_run_2", Arrays.toString(ordinary()), 4, second);
        record("interleaved_other_[6,7,1,2,3,4,5]", Arrays.toString(other()), 2, between);
        record("repeat_run_3_after_other", Arrays.toString(ordinary()), 4, third);
        assertEquals(4, first, "run 1: expected 4, actual " + first);
        assertEquals(4, second, "run 2: expected 4, actual " + second);
        assertEquals(2, between, "other input: expected 2, actual " + between);
        assertEquals(4, third, "run after other input: expected 4, actual " + third);
    }

    @Test
    void inputArrayIsNotModified() {
        int[] a = ordinary();
        int[] b = smallest();
        rotatedTimed(a);
        rotatedTimed(b);
        assertArrayEquals(new int[] {11, 12, 15, 18, 2, 5, 6, 8}, a, "ordinary input must be unchanged");
        assertArrayEquals(new int[] {3, 1, 2}, b, "smallest input must be unchanged");
    }

    @Test
    void mainReadsInjectedStdinAndRestoresStreams() throws IOException {
        InputStream inBefore = System.in;
        PrintStream outBefore = System.out;

        String ordinaryOut = runMain("8\n11 12 15 18 2 5 6 8\n");
        String smallestOut = runMain("3\n3 1 2\n");
        String ordinaryAgain = runMain("8\n11 12 15 18 2 5 6 8\n");

        record("main_stdin_ordinary", "8 / 11 12 15 18 2 5 6 8", 4, ordinaryOut.replaceAll("\\D+", " ").trim().split(" ")[0]);
        assertEquals("The array has been rotated 4 times", ordinaryOut);
        assertEquals("The array has been rotated 1 times", smallestOut);
        assertEquals("The array has been rotated 4 times", ordinaryAgain, "earlier main runs must not affect a later one");
        assertSame(inBefore, System.in, "System.in must be restored");
        assertSame(outBefore, System.out, "System.out must be restored");
        assertTrue(inBefore != null);
    }

    // ---- Defect demonstrations: only run with R45_RUN_DEFECTS=1; each is EXPECTED to fail on the audited source ----

    @Test
    @EnabledIfEnvironmentVariable(named = "R45_RUN_DEFECTS", matches = "1")
    void defectSingleElementArrayThrows() {
        // Hand trace: low=0, high=0, mid=0 -> a[mid - 1] is a[-1] -> ArrayIndexOutOfBoundsException.
        assertEquals(0, rotatedTimed(new int[] {7}), "single element [7]: expected 0 rotations");
    }

    @Test
    @EnabledIfEnvironmentVariable(named = "R45_RUN_DEFECTS", matches = "1")
    void defectSortedArrayNeverTerminates() {
        // Source comment: "[1,2,3,4] Number of rotations: 0 or 4(Both valid)".
        // Hand trace: low=0, high=3, mid=1 -> branch 2 sets high=2; then mid=1 again -> same state forever.
        int actual = rotatedTimed(new int[] {1, 2, 3, 4});
        assertTrue(actual == 0 || actual == 4, "[1,2,3,4]: expected 0 or 4, actual " + actual);
    }

    @Test
    @EnabledIfEnvironmentVariable(named = "R45_RUN_DEFECTS", matches = "1")
    void defectDocumentedExampleDisagreesWithCode() {
        // Source comment: "[15,17,2,3,5] Number of rotations: 3". Code returns the index of the minimum (2).
        assertEquals(3, rotatedTimed(new int[] {15, 17, 2, 3, 5}), "documented example [15,17,2,3,5]: expected 3");
    }
}
