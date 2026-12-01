package com.thealgorithms.datastructures.lists;

/**
 * Singly linked list with a tortoise-and-hare middle search.
 *
 * <p>Supported boundary: an empty list has no middle and {@link #getMiddle()} returns {@code null};
 * a one-element list returns that element; for even length the second of the two middle
 * elements (index {@code n / 2}, 0-based) is returned. Elements in {@link #toString()} are
 * formatted as {@code "[v0, v1, ...]"} (and {@code "[]"} when empty).
 *
 * @param <E> element type
 */
public class TortoiseHareAlgo<E> {
    /**
     * Singly linked list node used internally by {@link TortoiseHareAlgo}.
     *
     * <p>Boundary contract:
     * <ul>
     *   <li>Valid boundaries: 0 nodes ({@code head == null}, {@link #getMiddle()} returns {@code null}),
     *       1 node (index 0 returned), and 2 nodes (second middle, index 1, returned).</li>
     *   <li>Valid interior: chains of length {@code n >= 3} constructed via {@link #append(Object)},
     *       where {@link #getMiddle()} returns index {@code n / 2} (0-based).</li>
     *   <li>Unsupported / undefined: external instantiation (constructor is {@code private}) and
     *       cyclic or externally mutated {@code next} chains; {@code null} element values are
     *       accepted without rejection as {@code append} imposes no null guard.</li>
     * </ul>
     *
     * @param <E> element type stored in the node
     */
    static final class Node<E> {
        Node<E> next;
        E value;

        private Node(E value, Node<E> next) {
            this.value = value;
            this.next = next;
        }
    }

    private Node<E> head = null;

    public TortoiseHareAlgo() {
        head = null;
    }

    public void append(E value) {
        Node<E> newNode = new Node<>(value, null);
        if (head == null) {
            head = newNode;
            return;
        }
        Node<E> current = head;
        while (current.next != null) {
            current = current.next;
        }
        current.next = newNode;
    }

    public E getMiddle() {
        if (head == null) {
            return null;
        }

        Node<E> slow = head;
        Node<E> fast = head;

        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
        }

        return slow.value;
    }

    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder("[");
        Node<E> current = head;
        while (current != null) {
            sb.append(current.value);
            if (current.next != null) {
                sb.append(", ");
            }
            current = current.next;
        }
        sb.append("]");
        return sb.toString();
    }
}
