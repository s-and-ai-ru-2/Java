package com.thealgorithms.matrix;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;

import java.util.Arrays;
import java.util.stream.Stream;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

class MirrorOfMatrixReferenceTest {

    @ParameterizedTest(name = "explicit mirror table case {index}")
    @MethodSource("mirrors")
    void matchesAnIndependentLiteralTable(double[][] input, double[][] expected) {
        double[][] before = Arrays.stream(input).map(double[]::clone).toArray(double[][]::new);
        double[][] actual = MirrorOfMatrix.mirrorMatrix(input);
        assertEquals(expected.length, actual.length, "row count");
        assertNotSame(input, actual, "result allocation");
        for (int row = 0; row < expected.length; row++) {
            assertEquals(expected[row].length, actual[row].length, "column count at row " + row);
            assertNotSame(input[row], actual[row], "result row allocation");
            assertArrayEquals(before[row], input[row], "input row unchanged");
            for (int column = 0; column < expected[row].length; column++) {
                assertEquals(expected[row][column], actual[row][column], "cell [" + row + "][" + column + "]");
            }
        }
    }

    // Each right-hand matrix is literal: neither mirrorMatrix nor reverseRow builds the oracle.
    static Stream<Arguments> mirrors() {
        return Stream.of(
            Arguments.of(new double[][] {{0}}, new double[][] {{0}}),
            Arguments.of(new double[][] {{1}}, new double[][] {{1}}),
            Arguments.of(new double[][] {{-1}}, new double[][] {{-1}}),
            Arguments.of(new double[][] {{0, 1}}, new double[][] {{1, 0}}),
            Arguments.of(new double[][] {{1, 0}}, new double[][] {{0, 1}}),
            Arguments.of(new double[][] {{-1, 1}}, new double[][] {{1, -1}}),
            Arguments.of(new double[][] {{1, 1}}, new double[][] {{1, 1}}),
            Arguments.of(new double[][] {{0, 1, 2}}, new double[][] {{2, 1, 0}}),
            Arguments.of(new double[][] {{2, 0, 1}}, new double[][] {{1, 0, 2}}),
            Arguments.of(new double[][] {{-2, 0, 3}}, new double[][] {{3, 0, -2}}),
            Arguments.of(new double[][] {{1, 2, 3, 4}}, new double[][] {{4, 3, 2, 1}}),
            Arguments.of(new double[][] {{0, 0, 0, 1}}, new double[][] {{1, 0, 0, 0}}),
            Arguments.of(new double[][] {{1}, {2}}, new double[][] {{1}, {2}}),
            Arguments.of(new double[][] {{0}, {-1}, {2}}, new double[][] {{0}, {-1}, {2}}),
            Arguments.of(new double[][] {{1, 2}, {3, 4}}, new double[][] {{2, 1}, {4, 3}}),
            Arguments.of(new double[][] {{0, 1}, {2, 0}}, new double[][] {{1, 0}, {0, 2}}),
            Arguments.of(new double[][] {{-1, -2}, {-3, -4}}, new double[][] {{-2, -1}, {-4, -3}}),
            Arguments.of(new double[][] {{1, 1}, {1, 1}}, new double[][] {{1, 1}, {1, 1}}),
            Arguments.of(new double[][] {{1, 2, 3}, {4, 5, 6}}, new double[][] {{3, 2, 1}, {6, 5, 4}}),
            Arguments.of(new double[][] {{0, -1, 2}, {3, 0, -4}}, new double[][] {{2, -1, 0}, {-4, 0, 3}}),
            Arguments.of(new double[][] {{1, 2}, {3, 4}, {5, 6}}, new double[][] {{2, 1}, {4, 3}, {6, 5}}),
            Arguments.of(new double[][] {{0, 1}, {0, 2}, {0, 3}}, new double[][] {{1, 0}, {2, 0}, {3, 0}}),
            Arguments.of(new double[][] {{1, 2, 3}, {4, 0, 6}, {7, 8, 9}}, new double[][] {{3, 2, 1}, {6, 0, 4}, {9, 8, 7}}),
            Arguments.of(new double[][] {{1, 2, 3, 4}, {5, 6, 7, 8}}, new double[][] {{4, 3, 2, 1}, {8, 7, 6, 5}}));
    }
}
