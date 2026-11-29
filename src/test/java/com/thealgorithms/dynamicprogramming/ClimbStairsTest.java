package com.thealgorithms.dynamicprogramming;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

public class ClimbStairsTest {

    @Test
    void climbStairsTestForTwo() {
        assertEquals(2, ClimbingStairs.numberOfWays(2));
    }

    @Test
    void climbStairsTestForZero() {
        assertEquals(0, ClimbingStairs.numberOfWays(0));
    }

    @Test
    void climbStairsTestForOne() {
        assertEquals(1, ClimbingStairs.numberOfWays(1));
    }

    @Test
    void climbStairsTestForFive() {
        assertEquals(8, ClimbingStairs.numberOfWays(5));
    }

    @Test
    void climbStairsTestForThree() {
        assertEquals(3, ClimbingStairs.numberOfWays(3));
    }

    @Test
    void testR45T027WorkedExampleAndFixture() {
        // Smallest valid input (preconditions: ClimbingStairs.java lines 42, 44, 51)
        assertEquals(0, ClimbingStairs.numberOfWays(0));
        // Ordinary input (preconditions: ClimbingStairs.java lines 8, 42, 46)
        // Hand-calculated DP states for n=5: (1,1)->(1,2)->(2,3)->(3,5)->(5,8)
        assertEquals(8, ClimbingStairs.numberOfWays(5));
        assertEquals(5, ClimbingStairs.numberOfWays(4));
    }
}
