package com.thealgorithms.maths;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import org.junit.jupiter.api.Test;

/**
 * Contract regression tests for {@link ComplexNumberMultiply#multiply(String, String)}.
 *
 * <p>Literal inputs and independently hand-computed expected outputs are specified here;
 * no expected value is computed by calling the implementation under test.
 *
 * <p>Preconditions (source line numbers verified by {@code work/R45-T011/check.py}):
 * <ul>
 *   <li>Input format check ({@code parse}): {@code num == null || !num.matches("-?\\d+\\+-?\\d+i")}
 *       throws {@link IllegalArgumentException}.</li>
 *   <li>Formula ({@code multiply}): {@code real = a[0] * b[0] - a[1] * b[1]},
 *       {@code imaginary = a[0] * b[1] + a[1] * b[0]}, formatted as {@code real + "+" + imaginary + "i"}.</li>
 * </ul>
 */
class ComplexNumberMultiplyContractTest {

    private static void record(String caseName, String num1, String num2, String expected, String actual)
        throws IOException {
        String dir = System.getenv("R45_EVIDENCE_DIR");
        if (dir == null || dir.isEmpty()) {
            return;
        }
        Path file = Paths.get(dir).resolve("evidence_cases.tsv");
        if (!Files.exists(file)) {
            Files.writeString(
                file,
                "case\tnum1\tnum2\texpected\tactual\tstatus\n",
                StandardCharsets.UTF_8
            );
        }
        String status = expected.equals(actual) ? "PASS" : "FAIL";
        String row = String.join("\t", caseName, String.valueOf(num1), String.valueOf(num2), expected, actual, status)
            + "\n";
        Files.writeString(file, row, StandardCharsets.UTF_8, StandardOpenOption.APPEND);
    }

    @Test
    void smallestValidInputZeroTimesZero() throws IOException {
        // Hand calculation: (0 + 0i)(0 + 0i) = (0*0 - 0*0) + (0*0 + 0*0)i = 0+0i
        String expected = "0+0i";
        String actual = ComplexNumberMultiply.multiply("0+0i", "0+0i");
        record("smallest_valid", "0+0i", "0+0i", expected, actual);
        assertEquals(expected, actual, "expected 0+0i, actual " + actual);
    }

    @Test
    void ordinaryInputOnePlusTwoITimesThreePlusFourI() throws IOException {
        // Hand calculation: (1 + 2i)(3 + 4i) = (1*3 - 2*4) + (1*4 + 2*3)i = -5+10i
        String expected = "-5+10i";
        String actual = ComplexNumberMultiply.multiply("1+2i", "3+4i");
        record("ordinary_input", "1+2i", "3+4i", expected, actual);
        assertEquals(expected, actual, "expected -5+10i, actual " + actual);
    }

    @Test
    void repeatedNegativeImaginaryBoundary() throws IOException {
        // Hand calculation: (1 - i)(1 - i) = (1*1 - (-1)*(-1)) + (1*(-1) + (-1)*1)i = 0+-2i
        String expected = "0+-2i";
        String actual = ComplexNumberMultiply.multiply("1+-1i", "1+-1i");
        record("repeated_negative_imag", "1+-1i", "1+-1i", expected, actual);
        assertEquals(expected, actual, "expected 0+-2i, actual " + actual);
    }

    @Test
    void repeatedNegativeRealBoundary() throws IOException {
        // Hand calculation: (-1 + 0i)(-1 + 0i) = ((-1)*(-1) - 0*0) + ((-1)*0 + 0*(-1))i = 1+0i
        String expected = "1+0i";
        String actual = ComplexNumberMultiply.multiply("-1+0i", "-1+0i");
        record("repeated_negative_real", "-1+0i", "-1+0i", expected, actual);
        assertEquals(expected, actual, "expected 1+0i, actual " + actual);
    }

    @Test
    void purityAndNoObservableMutationAcrossRepeatedCalls() throws IOException {
        String a = "1+2i";
        String b = "3+4i";
        String first = ComplexNumberMultiply.multiply(a, b);
        String interleaved = ComplexNumberMultiply.multiply("0+1i", "0+1i");
        String second = ComplexNumberMultiply.multiply(a, b);

        assertSame("1+2i", a, "input reference a must remain unchanged");
        assertSame("3+4i", b, "input reference b must remain unchanged");
        assertEquals("1+2i", a);
        assertEquals("3+4i", b);
        assertEquals("-5+10i", first);
        assertEquals("-1+0i", interleaved);
        assertEquals("-5+10i", second, "repeated call must return identical result");
        record("purity_interleaved", "0+1i", "0+1i", "-1+0i", interleaved);
        record("purity_repeat", a, b, "-5+10i", second);
    }

    @Test
    void invalidAndNullInputsThrowIllegalArgumentException() throws IOException {
        IllegalArgumentException nullFirst = assertThrows(
            IllegalArgumentException.class,
            () -> ComplexNumberMultiply.multiply(null, "1+1i")
        );
        assertTrue(nullFirst.getMessage().startsWith("Invalid complex number format:"));
        record("invalid_null_first", null, "1+1i", "IllegalArgumentException", nullFirst.getClass().getSimpleName());

        IllegalArgumentException nullSecond = assertThrows(
            IllegalArgumentException.class,
            () -> ComplexNumberMultiply.multiply("1+1i", null)
        );
        assertTrue(nullSecond.getMessage().startsWith("Invalid complex number format:"));
        record("invalid_null_second", "1+1i", null, "IllegalArgumentException", nullSecond.getClass().getSimpleName());

        IllegalArgumentException emptyInput = assertThrows(
            IllegalArgumentException.class,
            () -> ComplexNumberMultiply.multiply("", "1+1i")
        );
        assertTrue(emptyInput.getMessage().startsWith("Invalid complex number format:"));
        record("invalid_empty", "", "1+1i", "IllegalArgumentException", emptyInput.getClass().getSimpleName());

        IllegalArgumentException minusSignInput = assertThrows(
            IllegalArgumentException.class,
            () -> ComplexNumberMultiply.multiply("1-1i", "1+1i")
        );
        assertTrue(minusSignInput.getMessage().startsWith("Invalid complex number format:"));
        record("invalid_minus_form", "1-1i", "1+1i", "IllegalArgumentException", minusSignInput.getClass().getSimpleName());
    }
}
