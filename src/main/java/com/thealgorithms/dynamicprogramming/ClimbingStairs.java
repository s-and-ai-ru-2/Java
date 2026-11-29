package com.thealgorithms.dynamicprogramming;

/**
 * A dynamic programming solution for the "Climbing Stairs" problem.
 * Returns the no. of distinct ways to climb to the top
 * of a staircase when you can climb either 1 or 2 steps at a time.
 *
 * <p>For example, if there are 5 steps, the 8 distinct ways to climb are:
 * 1-1-1-1-1, 1-1-1-2, 1-2-1-1, 2-1-1-1, 2-2-1, 1-1-2-1, 1-2-2, 2-1-2.</p>
 *
 * <h2>Decisive State Transition &amp; Worked Trace</h2>
 * <p>At each step {@code i} from {@code 2} to {@code n}, the transition
 * {@code next = curr + prev} sums the ways to reach step {@code i - 1} ({@code curr})
 * and step {@code i - 2} ({@code prev}), then shifts {@code (prev, curr) = (curr, next)}.</p>
 * <ul>
 *   <li>{@code n = 0} (smallest valid input): returns {@code 0} via the base-case check.</li>
 *   <li>{@code n = 5} (ordinary input): starts with {@code prev = 1, curr = 1}, then
 *       {@code i=2 -> (1, 2)}, {@code i=3 -> (2, 3)}, {@code i=4 -> (3, 5)},
 *       {@code i=5 -> (5, 8)}, returning {@code 8}.</li>
 * </ul>
 *
 * <h2>Example Usage</h2>
 * <pre>{@code
 * import com.thealgorithms.dynamicprogramming.ClimbingStairs;
 *
 * public class ClimbingStairsExample {
 *     public static void main(String[] args) {
 *         System.out.println(ClimbingStairs.numberOfWays(0)); // Output: 0
 *         System.out.println(ClimbingStairs.numberOfWays(5)); // Output: 8
 *     }
 * }
 * }</pre>
 */
public final class ClimbingStairs {

    private ClimbingStairs() {
    }

    /**
     * Calculates the no. of distinct ways to climb a staircase with n steps.
     *
     * @param n the no. of steps in the staircase (non-negative integer)
     * @return the no. of distinct ways to climb to the top
     *         - Returns 0 if n is 0 (no steps to climb).
     *         - Returns 1 if n is 1 (only one way to climb).
     *         - For n > 1, it returns the total no. of ways to climb.
     */
    public static int numberOfWays(int n) {

        // Base case: if there are no steps or only one step, return n.
        if (n == 1 || n == 0) {
            return n;
        }

        int prev = 1; // Ways to reach the step before the current one (step 1)
        int curr = 1; // Ways to reach the current step (step 2)
        int next; // Total ways to reach the next step

        for (int i = 2; i <= n; i++) { // step 2 to n
            next = curr + prev;

            // Move the pointers to the next step
            prev = curr;
            curr = next;
        }

        return curr; // Ways to reach the nth step
    }
}
