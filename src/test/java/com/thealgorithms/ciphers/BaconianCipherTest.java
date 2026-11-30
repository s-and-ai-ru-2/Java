package com.thealgorithms.ciphers;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class BaconianCipherTest {
    @Test
    public void testEncryptEmpty() {
        BaconianCipher bc = new BaconianCipher();
        assertEquals("", bc.encrypt(""));
    }
    @Test
    public void testEncryptNull() {
        BaconianCipher bc = new BaconianCipher();
        assertThrows(IllegalArgumentException.class, () -> bc.encrypt(null));
    }
}
