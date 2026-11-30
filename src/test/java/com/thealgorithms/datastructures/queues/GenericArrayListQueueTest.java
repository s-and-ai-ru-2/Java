package com.thealgorithms.datastructures.queues;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class GenericArrayListQueueTest {

    @Test
    void testAdd() {
        GenericArrayListQueue<Integer> queue = new GenericArrayListQueue<>();
        assertTrue(queue.add(10));
        assertTrue(queue.add(20));
        assertEquals(10, queue.peek()); // Ensure the first added element is at the front
    }

    @Test
    void testPeek() {
        GenericArrayListQueue<Integer> queue = new GenericArrayListQueue<>();
        assertNull(queue.peek(), "Peek should return null for an empty queue");

        queue.add(10);
        queue.add(20);

        assertEquals(10, queue.peek(), "Peek should return the first element (10)");
        queue.poll();
        assertEquals(20, queue.peek(), "Peek should return the next element (20) after poll");
    }

    @Test
    void testPoll() {
        GenericArrayListQueue<Integer> queue = new GenericArrayListQueue<>();
        assertNull(queue.poll(), "Poll should return null for an empty queue");

        queue.add(10);
        queue.add(20);

        assertEquals(10, queue.poll(), "Poll should return and remove the first element (10)");
        assertEquals(20, queue.poll(), "Poll should return and remove the next element (20)");
        assertNull(queue.poll(), "Poll should return null when queue is empty after removals");
    }

    @Test
    void testIsEmpty() {
        GenericArrayListQueue<Integer> queue = new GenericArrayListQueue<>();
        assertTrue(queue.isEmpty(), "Queue should initially be empty");

        queue.add(30);
        assertFalse(queue.isEmpty(), "Queue should not be empty after adding an element");
        queue.poll();
        assertTrue(queue.isEmpty(), "Queue should be empty after removing the only element");
    }

    @Test
    void testClearQueueAndReuse() {
        GenericArrayListQueue<Integer> queue = new GenericArrayListQueue<>();
        queue.add(5);
        queue.add(10);
        queue.poll();
        queue.poll(); // Remove all elements

        assertTrue(queue.isEmpty(), "Queue should be empty after all elements are removed");
        assertNull(queue.peek(), "Peek should return null on an empty queue after clear");
        assertTrue(queue.add(15), "Queue should be reusable after being emptied");
        assertEquals(15, queue.peek(), "Newly added element should be accessible in the empty queue");
    }

    @Test
    void testOrderMaintained() {
        GenericArrayListQueue<String> queue = new GenericArrayListQueue<>();
        queue.add("First");
        queue.add("Second");
        queue.add("Third");

        assertEquals("First", queue.poll(), "Order should be maintained; expected 'First'");
        assertEquals("Second", queue.poll(), "Order should be maintained; expected 'Second'");
        assertEquals("Third", queue.poll(), "Order should be maintained; expected 'Third'");
    }

    @Test
    void testVariousDataTypes() {
        GenericArrayListQueue<Double> queue = new GenericArrayListQueue<>();
        queue.add(1.1);
        queue.add(2.2);

        assertEquals(1.1, queue.peek(), "Queue should handle Double data type correctly");
        assertEquals(1.1, queue.poll(), "Poll should return correct Double value");
        assertEquals(2.2, queue.peek(), "Peek should show next Double value in the queue");
    }

    @Test
    void testEmptyPollAndPeekBehavior() {
        GenericArrayListQueue<Integer> queue = new GenericArrayListQueue<>();
        assertNull(queue.peek(), "Peek on an empty queue should return null");
        assertNull(queue.poll(), "Poll on an empty queue should return null");
    }

    @Test
    void testR45T030IsEmptyFixtureAndInstanceIsolation() {
        GenericArrayListQueue<String> queue1 = new GenericArrayListQueue<>();
        GenericArrayListQueue<String> queue2 = new GenericArrayListQueue<>();

        // Initial documented empty-state behavior
        assertTrue(queue1.isEmpty(), "New queue1 should report isEmpty() == true");
        assertNull(queue1.peek(), "Empty queue1 peek() should return null");
        assertNull(queue1.poll(), "Empty queue1 poll() should return null");

        // Separate instances do not share contents
        assertTrue(queue2.add("X"));
        assertFalse(queue2.isEmpty(), "queue2 should not be empty after adding X");
        assertTrue(queue1.isEmpty(), "queue1 must remain empty when queue2 is mutated");
        assertNull(queue1.peek(), "queue1 peek() must remain null when queue2 is mutated");

        // Fixture: Enqueue A, B, C -> remove twice -> insert D -> drain
        java.util.List<String> removed = new java.util.ArrayList<>();
        assertTrue(queue1.add("A"));
        assertFalse(queue1.isEmpty(), "Queue should be non-empty after enqueue A");
        assertEquals("A", queue1.peek());

        assertTrue(queue1.add("B"));
        assertFalse(queue1.isEmpty(), "Queue should be non-empty after enqueue B");
        assertEquals("A", queue1.peek());

        assertTrue(queue1.add("C"));
        assertFalse(queue1.isEmpty(), "Queue should be non-empty after enqueue C");
        assertEquals("A", queue1.peek());

        removed.add(queue1.poll());
        assertFalse(queue1.isEmpty(), "Queue should still have 2 elements after first removal");
        assertEquals("B", queue1.peek());

        removed.add(queue1.poll());
        assertFalse(queue1.isEmpty(), "Queue should still have 1 element after second removal");
        assertEquals("C", queue1.peek());

        assertTrue(queue1.add("D"));
        assertFalse(queue1.isEmpty(), "Queue should have 2 elements after inserting D");
        assertEquals("C", queue1.peek());

        removed.add(queue1.poll());
        assertFalse(queue1.isEmpty(), "Queue should still have D after removing C");
        assertEquals("D", queue1.peek());

        removed.add(queue1.poll());
        assertTrue(queue1.isEmpty(), "Queue should be empty after draining D");
        assertNull(queue1.peek(), "Drained queue peek() should return null");
        assertNull(queue1.poll(), "Drained queue poll() should return null");

        assertEquals(java.util.List.of("A", "B", "C", "D"), removed, "FIFO removal order must be A, B, C, D");
    }
}
