package com.thealgorithms.divideandconquer;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;

import org.junit.jupiter.api.Test;

class StrassenMatrixMultiplicationTest {

    StrassenMatrixMultiplication smm = new StrassenMatrixMultiplication();

    // Strassen Matrix Multiplication can only be allplied to matrices of size 2^n
    // and has to be a Square Matrix

    @Test
    public void strassenMatrixMultiplicationTest2x2() {
        int[][] a = {{1, 2}, {3, 4}};
        int[][] b = {{5, 6}, {7, 8}};
        int[][] expResult = {{19, 22}, {43, 50}};
        int[][] actResult = smm.multiply(a, b);
        assertArrayEquals(expResult, actResult);
    }

    @Test
    void strassenMatrixMultiplicationTest4x4() {
        int[][] a = {{1, 2, 5, 4}, {9, 3, 0, 6}, {4, 6, 3, 1}, {0, 2, 0, 6}};
        int[][] b = {{1, 0, 4, 1}, {1, 2, 0, 2}, {0, 3, 1, 3}, {1, 8, 1, 2}};
        int[][] expResult = {{7, 51, 13, 28}, {18, 54, 42, 27}, {11, 29, 20, 27}, {8, 52, 6, 16}};
        int[][] actResult = smm.multiply(a, b);
        assertArrayEquals(expResult, actResult);
    }

    @Test

    void strassenMatrixMultiplicationTestNegetiveNumber4x4() {
        int[][] a = {{1, 2, 3, 4}, {5, 6, 7, 8}, {9, 10, 11, 12}, {13, 14, 15, 16}};
        int[][] b = {{1, -2, -3, 4}, {4, -3, -2, 1}, {5, -6, -7, 8}, {8, -7, -6, -5}};
        int[][] expResult = {{56, -54, -52, 10}, {128, -126, -124, 42}, {200, -198, -196, 74}, {272, -270, -268, 106}};
        int[][] actResult = smm.multiply(a, b);
        assertArrayEquals(expResult, actResult);
    }

    @Test
    void testR45T029FixturesAndScalingCorrectness() {
        // 1x1 matrix fixture
        int[][] a1 = {{7}};
        int[][] b1 = {{6}};
        assertArrayEquals(new int[][] {{42}}, smm.multiply(a1, b1));

        // Zero-containing matrix fixtures
        int[][] aZero = {{0, 2}, {3, 0}};
        int[][] bZero = {{4, 0}, {0, 5}};
        assertArrayEquals(new int[][] {{0, 10}, {12, 0}}, smm.multiply(aZero, bZero));

        int[][] allZeros = {{0, 0}, {0, 0}};
        int[][] nonZero = {{1, 2}, {3, 4}};
        assertArrayEquals(new int[][] {{0, 0}, {0, 0}}, smm.multiply(allZeros, nonZero));

        // Deterministic seeded 16x16 correctness check against naive O(n^3) multiplication
        int n = 16;
        java.util.Random rng = new java.util.Random(2601010381L);
        int[][] a16 = new int[n][n];
        int[][] b16 = new int[n][n];
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                a16[i][j] = rng.nextInt(21) - 10;
                b16[i][j] = rng.nextInt(21) - 10;
            }
        }
        int[][] expected16 = new int[n][n];
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                int sum = 0;
                for (int k = 0; k < n; k++) {
                    sum += a16[i][k] * b16[k][j];
                }
                expected16[i][j] = sum;
            }
        }
        assertArrayEquals(expected16, smm.multiply(a16, b16));
    }
}
