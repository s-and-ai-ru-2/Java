package com.thealgorithms.maths;

/**
 * Multiplies two complex numbers represented as strings in the form "a+bi".
 * Supports negative values and validates input format.
 *
 * <p>Contract:
 * <ul>
 *   <li>Accepted input format: {@code -?\d+\+-?\d+i} (non-null).</li>
 *   <li>Output format: {@code real+imaginaryi} (for example, {@code -5+10i} or {@code 0+-2i}).</li>
 *   <li>Precondition failures: throws {@link IllegalArgumentException} for {@code null} or malformed input.</li>
 *   <li>Purity and state: immutable {@link String} inputs are never mutated and no external state is read or modified.</li>
 * </ul>
 */
public final class ComplexNumberMultiply {

    private ComplexNumberMultiply() {
    }

    private static int[] parse(String num) {
        if (num == null || !num.matches("-?\\d+\\+-?\\d+i")) {
            throw new IllegalArgumentException("Invalid complex number format: " + num);
        }

        String[] parts = num.split("\\+");
        int real = Integer.parseInt(parts[0]);
        int imaginary = Integer.parseInt(parts[1].replace("i", ""));
        return new int[] {real, imaginary};
    }

    /**
     * Multiplies two complex numbers formatted as {@code -?\d+\+-?\d+i}.
     *
     * @param num1 first complex number string (not mutated)
     * @param num2 second complex number string (not mutated)
     * @return product formatted as {@code real+imaginaryi}
     * @throws IllegalArgumentException if either input is {@code null} or does not match {@code -?\d+\+-?\d+i}
     */
    public static String multiply(String num1, String num2) {
        int[] a = parse(num1);
        int[] b = parse(num2);

        int real = a[0] * b[0] - a[1] * b[1];
        int imaginary = a[0] * b[1] + a[1] * b[0];

        return real + "+" + imaginary + "i";
    }
}
