package com.thealgorithms.datastructures.lists;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.invoke.MethodHandles;
import java.lang.reflect.Field;
import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

class SelfOrganizingLinkedListContractTest {

    @Test
    void emptyListIsSupported() throws ReflectiveOperationException {
        SelfOrganizingLinkedList<String> list = new SelfOrganizingLinkedList<>();
        assertFalse(list.search("A"));
        assertTrue(list.isEmpty());
        assertEquals(0, list.getSize());
        Assertions.assertNull(list.getHeadValue());
        Assertions.assertNull(read(list, "head"));
    }

    @Test
    void singletonSearchPreservesItsNodeAndNullTail() throws ReflectiveOperationException {
        SelfOrganizingLinkedList<String> list = new SelfOrganizingLinkedList<>();
        list.insert("A");
        Object a = read(list, "head");
        assertTrue(list.search("A"));
        assertFalse(list.search("missing"));
        assertEquals("A", list.getHeadValue());
        assertEquals(1, list.getSize());
        assertFalse(list.isEmpty());
        assertSame(a, read(list, "head"));
        assertNode(a, "A", null);
    }

    @Test
    void movingMiddleOfABCRewiresTheOriginalNodes() throws ReflectiveOperationException {
        SelfOrganizingLinkedList<String> list = abc();
        Object a = read(list, "head");
        Object b = read(a, "next");
        Object c = read(b, "next");
        assertNode(a, "A", b);
        assertNode(b, "B", c);
        assertNode(c, "C", null);

        assertTrue(list.search("B"));
        assertEquals("B", list.getHeadValue());
        assertEquals(3, list.getSize());
        assertSame(b, read(list, "head"));
        assertNode(b, "B", a);
        assertNode(a, "A", c);
        assertNode(c, "C", null);
    }

    @Test
    void movingTailOfABCLeavesANullTerminatedChain() throws ReflectiveOperationException {
        SelfOrganizingLinkedList<String> list = abc();
        Object a = read(list, "head");
        Object b = read(a, "next");
        Object c = read(b, "next");
        assertTrue(list.search("C"));
        assertEquals("C", list.getHeadValue());
        assertEquals(3, list.getSize());
        assertSame(c, read(list, "head"));
        assertNode(c, "C", a);
        assertNode(a, "A", b);
        assertNode(b, "B", null);
    }

    @Test
    void headAndMissingSearchesPreserveEveryLink() throws ReflectiveOperationException {
        SelfOrganizingLinkedList<String> list = abc();
        Object a = read(list, "head");
        Object b = read(a, "next");
        Object c = read(b, "next");
        assertTrue(list.search("A"));
        assertFalse(list.search("missing"));
        assertEquals("A", list.getHeadValue());
        assertEquals(3, list.getSize());
        assertSame(a, read(list, "head"));
        assertNode(a, "A", b);
        assertNode(b, "B", c);
        assertNode(c, "C", null);
    }

    @Test
    void duplicateValuesMoveOnlyTheFirstMatchingNode() throws ReflectiveOperationException {
        SelfOrganizingLinkedList<String> list = new SelfOrganizingLinkedList<>();
        list.insert("X");
        list.insert("A");
        list.insert("A");
        Object x = read(list, "head");
        Object firstA = read(x, "next");
        Object secondA = read(firstA, "next");
        assertTrue(list.search("A"));
        assertEquals("A", list.getHeadValue());
        assertEquals(3, list.getSize());
        assertSame(firstA, read(list, "head"));
        assertNode(firstA, "A", x);
        assertNode(x, "X", secondA);
        assertNode(secondA, "A", null);
    }

    @Test
    void nullIsAStoredAndSearchableValue() throws ReflectiveOperationException {
        SelfOrganizingLinkedList<String> list = new SelfOrganizingLinkedList<>();
        list.insert("A");
        list.insert(null);
        Object a = read(list, "head");
        Object nullNode = read(a, "next");
        assertTrue(list.search(null));
        Assertions.assertNull(list.getHeadValue());
        assertFalse(list.isEmpty());
        assertEquals(2, list.getSize());
        assertSame(nullNode, read(list, "head"));
        assertNode(nullNode, null, a);
        assertNode(a, "A", null);
    }

    private static SelfOrganizingLinkedList<String> abc() {
        SelfOrganizingLinkedList<String> list = new SelfOrganizingLinkedList<>();
        list.insert("A");
        list.insert("B");
        list.insert("C");
        return list;
    }

    // Read-only MethodHandles lookup verifies private links without setAccessible or adding a production API.
    private static Object read(Object owner, String name) throws ReflectiveOperationException {
        Class<?> ownerClass = owner.getClass();
        Field field = ownerClass.getDeclaredField(name);
        return MethodHandles.privateLookupIn(ownerClass, MethodHandles.lookup())
            .findVarHandle(ownerClass, name, field.getType())
            .get(owner);
    }

    private static void assertNode(Object node, String expectedValue, Object expectedNext) throws ReflectiveOperationException {
        assertEquals(expectedValue, read(node, "value"), "node value");
        assertSame(expectedNext, read(node, "next"), "next node identity");
    }
}
