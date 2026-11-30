package com.thealgorithms.datastructures.heaps;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;

import org.junit.jupiter.api.Test;

class HeapElementTest {

    @Test
    void testConstructorAndGetters() {
        HeapElement element = new HeapElement(5.0, "Info");
        assertEquals(5.0, element.getKey());
        assertEquals("Info", element.getInfo());
    }

    @Test
    void testConstructorWithNullInfo() {
        HeapElement element = new HeapElement(10);
        assertEquals(10, element.getKey());
        assertNull(element.getInfo());
    }

    @Test
    void testToString() {
        HeapElement element = new HeapElement(7.5, "TestInfo");
        assertEquals("Key: 7.5 - TestInfo", element.toString());

        HeapElement elementWithoutInfo = new HeapElement(3);
        assertEquals("Key: 3.0 - No additional info", elementWithoutInfo.toString());
    }

    @Test
    void testEquals() {
        HeapElement element1 = new HeapElement(2.5, "Data");
        HeapElement element2 = new HeapElement(2.5, "Data");
        HeapElement element3 = new HeapElement(3.0, "DifferentData");

        assertEquals(element1, element2); // Same key and info
        assertNotEquals(element1, element3); // Different key
        assertNotNull(element1);
        assertNotEquals("String", element1); // Check for different type
    }

    @Test
    void testHashCode() {
        HeapElement element1 = new HeapElement(4, "HashMe");
        HeapElement element2 = new HeapElement(4, "HashMe");
        HeapElement element3 = new HeapElement(4, "DifferentHash");

        assertEquals(element1.hashCode(), element2.hashCode()); // Same key and info
        assertNotEquals(element1.hashCode(), element3.hashCode()); // Different info
    }

    // R45-T019: Complexity experiment - HeapElement is O(1) for construction, getKey, getInfo, toString, equals, hashCode
    // Input size n = key value does not affect operation count; complexity is O(1) for all operations.
    // This is a data-class: no algorithmic scaling, just constant-time field access and comparison.
    @Test
    void testR45T019SmallestValidInput() {
        // Smallest valid input: key=0.0, info=null (HeapElement.java:80)
        // Expected: getKey()==0.0, getInfo()==null, toString()=="Key: 0.0 - No additional info"
        HeapElement smallest = new HeapElement(0.0);
        assertEquals(0.0, smallest.getKey(), "Precondition source line 80: key=0.0 stored as double");
        assertNull(smallest.getInfo(), "Precondition source line 82: additionalInfo=null");
        assertEquals("Key: 0.0 - No additional info", smallest.toString(),
            "Precondition source line 142: toString with null info");
    }

    @Test
    void testR45T019OrdinaryInputAndScalingCorrectness() {
        // Ordinary input: key=42.0, info="measurement" (HeapElement.java:37)
        // Expected: getKey()==42.0, getInfo()=="measurement", equals and hashCode consistent
        HeapElement elem = new HeapElement(42.0, "measurement");
        assertEquals(42.0, elem.getKey(), "Precondition source line 37: key stored as double");
        assertEquals("measurement", elem.getInfo(), "Precondition source line 38: info stored as Object");
        assertEquals("Key: 42.0 - measurement", elem.toString());
        HeapElement elemCopy = new HeapElement(42.0, "measurement");
        assertEquals(elem, elemCopy, "Equals contract: same key+info => equal");
        assertEquals(elem.hashCode(), elemCopy.hashCode(), "HashCode contract: equal objects have same hashCode");

        // Scaling experiment: construct N=10, 100, 1000 HeapElements; all O(1), verify outputs at boundary sizes
        // n=10: smallest meaningful batch
        for (int i = 0; i < 10; i++) {
            HeapElement e = new HeapElement((double) i, "v" + i);
            assertEquals((double) i, e.getKey());
        }
        // n=100: ordinary batch
        for (int i = 0; i < 100; i++) {
            HeapElement e = new HeapElement((double) i, "v" + i);
            assertEquals((double) i, e.getKey());
        }
        // n=1000: larger batch - still O(1) per operation (no algorithmic growth)
        for (int i = 0; i < 1000; i++) {
            HeapElement e = new HeapElement((double) i, "v" + i);
            assertEquals((double) i, e.getKey());
        }
        // Complexity claim: HeapElement construction, getKey, getInfo, equals, hashCode are all O(1)
        // because they perform a fixed number of field assignments and comparisons regardless of key magnitude.
    }
}
