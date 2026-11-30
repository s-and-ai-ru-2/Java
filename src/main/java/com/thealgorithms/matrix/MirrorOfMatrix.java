package com.thealgorithms.matrix;

// Problem Statement

import com.thealgorithms.matrix.utils.MatrixUtil;

/*
We have given an array of m x n (where m is the number of rows and n is the number of columns).
Print the new matrix in such a way that the new matrix is the mirror image of the original matrix.

The Original matrix is:   |   The Mirror matrix is:
1	2	3	              |   3	 2	 1
4	5	6	              |   6	 5	 4
7	8	9	              |   9	 8	 7

@author - Aman (https://github.com/Aman28801)
*/

public final class MirrorOfMatrix {
    private MirrorOfMatrix() {
    }

    /**
     * Mirrors each row of a nonempty rectangular matrix into newly allocated rows.
     * For example, {{1, 2, 3}, {4, 0, 6}} becomes {{3, 2, 1}, {6, 0, 4}}:
     * row order stays fixed, and each row's columns are reflected horizontally.
     * The input and its dimensions are unchanged; square matrices are not required.
     *
     * @param originalMatrix the matrix validated by MatrixUtil.validateInputMatrix
     * @return a separate matrix containing the reflected rows
     */
    public static double[][] mirrorMatrix(final double[][] originalMatrix) {
        MatrixUtil.validateInputMatrix(originalMatrix);

        int numRows = originalMatrix.length;
        int numCols = originalMatrix[0].length;

        double[][] mirroredMatrix = new double[numRows][numCols];

        for (int i = 0; i < numRows; i++) {
            mirroredMatrix[i] = MatrixUtil.reverseRow(originalMatrix[i]);
        }
        return mirroredMatrix;
    }
}
