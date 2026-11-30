package com.thealgorithms.datastructures.trees;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;

public class RedBlackBSTTest {

    private static final String EXPECTED_FULL_TREE =
        " R Key: 1 Parent: 2\n"
        + " B Key: 2 Parent: 4\n"
        + " R Key: 3 Parent: 2\n"
        + " B Key: 4 Parent: -1\n"
        + " R Key: 5 Parent: 6\n"
        + " B Key: 6 Parent: 4\n"
        + " R Key: 7 Parent: 6\n";

    private static String capturePrintTree(RedBlackBST tree, Object node) throws Exception {
        Class<?> nodeClass = Class.forName("com.thealgorithms.datastructures.trees.RedBlackBST$Node");
        Method printTreeMethod = RedBlackBST.class.getDeclaredMethod("printTree", nodeClass);

        PrintStream originalOut = System.out;
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        try {
            System.setOut(new PrintStream(out, true, StandardCharsets.UTF_8));
            printTreeMethod.invoke(tree, node);
        } finally {
            System.setOut(originalOut);
        }
        return out.toString(StandardCharsets.UTF_8);
    }

    private static RedBlackBST buildFixtureTree() throws Exception {
        RedBlackBST tree = new RedBlackBST();
        Class<?> nodeClass = Class.forName("com.thealgorithms.datastructures.trees.RedBlackBST$Node");
        Constructor<?> nodeCtor = nodeClass.getDeclaredConstructor(RedBlackBST.class, int.class);
        nodeCtor.setAccessible(true);

        Method insertMethod = RedBlackBST.class.getDeclaredMethod("insert", nodeClass);
        insertMethod.setAccessible(true);

        int[] keys = {4, 2, 6, 1, 3, 5, 7};
        for (int key : keys) {
            Object node = nodeCtor.newInstance(tree, key);
            insertMethod.invoke(tree, node);
        }
        return tree;
    }

    @Test
    void testPrintTreeAbsentResultAndValidCalls() throws Exception {
        RedBlackBST emptyTree = new RedBlackBST();
        Field nilField = RedBlackBST.class.getDeclaredField("nil");
        nilField.setAccessible(true);
        Field rootField = RedBlackBST.class.getDeclaredField("root");
        rootField.setAccessible(true);

        // 1. Empty/absent-result branch on an empty tree (RedBlackBST.java lines 30-31: if (node == nil) return;)
        Object emptyNil = nilField.get(emptyTree);
        Object emptyRoot = rootField.get(emptyTree);
        assertSame(emptyNil, emptyRoot);
        assertEquals("", capturePrintTree(emptyTree, emptyRoot));

        // 2. Build fixture tree with keys 4, 2, 6, 1, 3, 5, 7 using existing Node type
        RedBlackBST tree = buildFixtureTree();
        Object nilNode = nilField.get(tree);
        Object rootNode = rootField.get(tree);

        // Absent-result branch via sentinel nil on populated tree (RedBlackBST.java lines 30-31)
        assertEquals("", capturePrintTree(tree, nilNode));

        // 3. Verify caller-owned tree state remains valid: exercise printTree at a leaf (key 1)
        Field leftField = rootNode.getClass().getDeclaredField("left");
        leftField.setAccessible(true);
        Object node2 = leftField.get(rootNode);
        Object leaf1 = leftField.get(node2);
        assertEquals(" R Key: 1 Parent: 2\n", capturePrintTree(tree, leaf1));

        // 4. Ordinary valid call at the root (key 4) succeeds after the absent-result calls
        assertEquals(EXPECTED_FULL_TREE, capturePrintTree(tree, rootNode));
    }
}
