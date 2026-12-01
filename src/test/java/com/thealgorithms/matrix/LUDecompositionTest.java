package com.thealgorithms.matrix;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

public class LUDecompositionTest {

    private static final double EPSILON = 1e-9;

    @Test
    public void testLUDecomposition() {
        double[][] a = {{4, 3}, {6, 3}};

        LUDecomposition.LU lu = LUDecomposition.decompose(a);

        double[][] reconstructed = multiplyMatrices(lu.l, lu.u);

        for (int i = 0; i < a.length; i++) {
            assertArrayEquals(a[i], reconstructed[i], EPSILON);
        }
    }

    @Test
    public void testOneByOneMatrix() {
        LUDecomposition.LU lu =
            LUDecomposition.decompose(new double[][] {{5}});

        assertArrayEquals(new double[] {1}, lu.l[0], EPSILON);
        assertArrayEquals(new double[] {5}, lu.u[0], EPSILON);
    }

    @Test
    public void testZeroContainingMatrix() {
        double[][] a = {{2, 0}, {4, 3}};

        LUDecomposition.LU lu = LUDecomposition.decompose(a);

        assertArrayEquals(new double[] {1, 0}, lu.l[0], EPSILON);
        assertArrayEquals(new double[] {2, 0}, lu.u[0], EPSILON);
        assertArrayEquals(new double[] {2, 1}, lu.l[1], EPSILON);
        assertArrayEquals(new double[] {0, 3}, lu.u[1], EPSILON);
    }

    @Test
    public void testKnownExpectedValues() {
        double[][] a = {{4, 3}, {6, 3}};

        LUDecomposition.LU lu = LUDecomposition.decompose(a);

        assertArrayEquals(new double[] {1, 0}, lu.l[0], EPSILON);
        assertArrayEquals(new double[] {1.5, 1}, lu.l[1], EPSILON);
        assertArrayEquals(new double[] {4, 3}, lu.u[0], EPSILON);
        assertArrayEquals(new double[] {0, -1.5}, lu.u[1], EPSILON);
    }

    @Test
    public void testInputIsNotModified() {
        double[][] a = {{4, 3}, {6, 3}};
        double[][] original = {{4, 3}, {6, 3}};

        LUDecomposition.decompose(a);

        for (int i = 0; i < a.length; i++) {
            assertArrayEquals(original[i], a[i], EPSILON);
        }
    }

    @Test
    public void testTwentySmallMatricesAgainstExpectedResults() {
        for (int value = 1; value <= 20; value++) {
            double[][] a = {{value, 2}, {3, value + 4}};
            LUDecomposition.LU lu = LUDecomposition.decompose(a);

            double expectedLower = 3.0 / value;
            double expectedUpper = value + 4 - expectedLower * 2;

            assertArrayEquals(new double[] {1, 0}, lu.l[0], EPSILON);
            assertArrayEquals(new double[] {expectedLower, 1}, lu.l[1], EPSILON);
            assertArrayEquals(new double[] {value, 2}, lu.u[0], EPSILON);
            assertArrayEquals(new double[] {0, expectedUpper}, lu.u[1], EPSILON);
        }
    }

    private double[][] multiplyMatrices(double[][] a, double[][] b) {
        int n = a.length;
        double[][] c = new double[n][n];

        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                for (int k = 0; k < n; k++) {
                    c[i][j] += a[i][k] * b[k][j];
                }
            }
        }
        return c;
    }
}
