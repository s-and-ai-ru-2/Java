package com.thealgorithms.ciphers;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class BaconianCipherTest {

    BaconianCipher baconianCipher = new BaconianCipher();

    @Test
    void baconianCipherEncryptTest() {
        // given
        String plaintext = "MEET AT DAWN";

        // when
        String cipherText = baconianCipher.encrypt(plaintext);

        // then
        assertEquals("ABBAAAABAAAABAABAABBAAAAABAABBAAABBAAAAABABBAABBAB", cipherText);
    }

    @Test
    void emptyEncryptionReturnsEmptyCiphertextAndNextCallStillWorks() {
        // Source behavior: BaconianCipher.java line 44 removes nonletters;
        // lines 46-50 encode letters and return the builder, including when the loop is empty.
        assertEquals("", baconianCipher.encrypt(""));
        assertEquals("", baconianCipher.encrypt(" 123 !"));

        // The empty-result case leaves no shared state that could break the next call.
        assertEquals("ABBAAAABAAAABAABAABBAAAAABAABBAAABBAAAAABABBAABBAB", baconianCipher.encrypt("MEET AT DAWN"));
    }

    @Test
    void baconianCipherDecryptTest() {
        // given
        String ciphertext = "ABBAAAABAAAABAABAABBAAAAABAABBAAABBAAAAABABBAABBAB";

        // when
        String plainText = baconianCipher.decrypt(ciphertext);

        // then
        assertEquals("MEETATDAWN", plainText);
    }
}
