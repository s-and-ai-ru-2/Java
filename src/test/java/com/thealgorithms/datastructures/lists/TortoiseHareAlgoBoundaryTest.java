package com.thealgorithms.datastructures.lists;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.lang.reflect.Constructor;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import org.junit.jupiter.api.Test;

/**
 * Boundary tests for {@link TortoiseHareAlgo} and its inner {@code Node} chain.
 *
 * <p>{@code Node} has a private constructor, so chains are exercised through the
 * public API ({@code append}, {@code getMiddle}, {@code toString}). Literal inputs
 * and hand-computed expected outputs are written here; none are derived by calling
 * the code under test.
 *
 * <p>Preconditions (source line numbers verified by {@code work/R45-T012/check.py}):
 * <ul>
 *   <li>{@code Node} constructor is private: external callers cannot instantiate arbitrary nodes.</li>
 *   <li>Empty list ({@code head == null}): {@code getMiddle()} returns {@code null}, {@code toString()} returns {@code "[]"}.</li>
 *   <li>Middle loop ({@code fast != null && fast.next != null}): stops at index {@code floor(n / 2)} (0-based),
 *       selecting the second middle element on even lengths.</li>
 *   <li>{@code toString()} joins node values with {@code ", "} inside {@code "[...]"}.</li>
 * </ul>
 */
class TortoiseHareAlgoBoundaryTest {

    private static TortoiseHareAlgo<Integer> listOf(Integer... values) {
        TortoiseHareAlgo<Integer> list = new TortoiseHareAlgo<>();
        for (Integer v : values) {
            list.append(v);
        }
        return list;
    }

    private static void record(
        String category,
        String caseName,
        String input,
        String expectedMiddle,
        Object actualMiddle,
        String expectedStr,
        String actualStr
    ) throws IOException {
        String dir = System.getenv("R45_EVIDENCE_DIR");
        if (dir == null || dir.isEmpty()) {
            return;
        }
        Path file = Paths.get(dir).resolve("evidence_cases.tsv");
        if (!Files.exists(file)) {
            Files.writeString(
                file,
                "category\tcase\tinput\texpected_middle\tactual_middle\texpected_toString\tactual_toString\tstatus\n",
                StandardCharsets.UTF_8
            );
        }
        String actualMidStr = String.valueOf(actualMiddle);
        boolean ok = expectedMiddle.equals(actualMidStr) && expectedStr.equals(actualStr);
        String row = String.join(
            "\t",
            category,
            caseName,
            input,
            expectedMiddle,
            actualMidStr,
            expectedStr,
            actualStr,
            ok ? "PASS" : "FAIL"
        ) + "\n";
        Files.writeString(file, row, StandardCharsets.UTF_8, StandardOpenOption.APPEND);
    }

    // ---- Boundary 1: 0 nodes (empty list) vs 1 node (non-empty minimum) ----

    @Test
    void emptyListMiddleIsNullAndToStringIsEmptyBrackets() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf();
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record("valid_boundary_smallest", "empty_0_nodes", "[]", "null", actualMiddle, "[]", actualStr);
        assertNull(actualMiddle, "expected null for empty list");
        assertEquals("[]", actualStr);
    }

    @Test
    void singleNodeMiddleIsSoleElement() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf(7);
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record("valid_boundary", "single_1_node", "[7]", "7", actualMiddle, "[7]", actualStr);
        assertEquals(7, actualMiddle); // n=1 -> index 0
        assertEquals("[7]", actualStr);
    }

    // ---- Boundary 2: 2 nodes (first even length) vs 3 nodes (first odd interior) ----

    @Test
    void twoNodesMiddleIsSecondElement() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf(1, 2);
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record("valid_boundary", "two_nodes_even", "[1, 2]", "2", actualMiddle, "[1, 2]", actualStr);
        assertEquals(2, actualMiddle); // n=2 -> index 1
        assertEquals("[1, 2]", actualStr);
    }

    @Test
    void threeNodesMiddleIsIndexOneAndCommaSeparatedToString() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf(1, 2, 3);
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record("valid_interior_odd", "three_nodes_odd", "[1, 2, 3]", "2", actualMiddle, "[1, 2, 3]", actualStr);
        assertEquals(2, actualMiddle); // n=3 -> index 1
        assertEquals("[1, 2, 3]", actualStr);
    }

    // ---- Valid interior: larger even and odd chains ----

    @Test
    void fourNodesMiddleIsSecondMiddle() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf(1, 2, 3, 4);
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record("valid_interior_even", "four_nodes_even", "[1, 2, 3, 4]", "3", actualMiddle, "[1, 2, 3, 4]", actualStr);
        assertEquals(3, actualMiddle); // n=4 -> index 2
        assertEquals("[1, 2, 3, 4]", actualStr);
    }

    @Test
    void fiveNodesMiddleIsIndexTwo() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf(10, 20, 30, 40, 50);
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record(
            "valid_interior_odd",
            "five_nodes_odd",
            "[10, 20, 30, 40, 50]",
            "30",
            actualMiddle,
            "[10, 20, 30, 40, 50]",
            actualStr
        );
        assertEquals(30, actualMiddle); // n=5 -> index 2
        assertEquals("[10, 20, 30, 40, 50]", actualStr);
    }

    // ---- Boundary 3: null element values (left unconstrained by Node) vs non-null ----

    @Test
    void singleNullElementIsStoredInNodeUnlikeEmptyList() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf((Integer) null);
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record("boundary_null_element", "single_null_node", "[null]", "null", actualMiddle, "[null]", actualStr);
        assertNull(actualMiddle);
        assertEquals("[null]", actualStr);
    }

    @Test
    void interiorNullElementIsReturnedAsMiddle() throws IOException {
        TortoiseHareAlgo<Integer> list = listOf(1, null, 3);
        Integer actualMiddle = list.getMiddle();
        String actualStr = list.toString();
        record(
            "boundary_null_element",
            "interior_null_middle",
            "[1, null, 3]",
            "null",
            actualMiddle,
            "[1, null, 3]",
            actualStr
        );
        assertNull(actualMiddle);
        assertEquals("[1, null, 3]", actualStr);
    }

    // ---- Unsupported boundary: Node constructor is private (not externally constructible) ----

    @Test
    void nodeConstructorIsPrivateSoExternalInstantiationIsUnsupported() throws IOException {
        Constructor<?>[] ctors = TortoiseHareAlgo.Node.class.getDeclaredConstructors();
        assertEquals(1, ctors.length, "Node should declare a single constructor");
        boolean isPrivate = Modifier.isPrivate(ctors[0].getModifiers());
        record(
            "unsupported_external_node",
            "private_node_constructor",
            "Node(E, Node<E>)",
            "private",
            isPrivate ? "private" : "non-private",
            "N/A",
            "N/A"
        );
        assertTrue(isPrivate, "Node(value, next) must remain private");
    }
}
