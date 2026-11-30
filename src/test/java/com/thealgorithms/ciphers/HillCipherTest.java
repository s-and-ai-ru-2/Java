package com.thealgorithms.ciphers;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class HillCipherTest {

    HillCipher hillCipher = new HillCipher();

    @Test
    void hillCipherEncryptTest() {
        // given
        String message = "ACT"; // Plaintext message
        int[][] keyMatrix = {{6, 24, 1}, {13, 16, 10}, {20, 17, 15}}; // Encryption key matrix

        // when
        String cipherText = hillCipher.encrypt(message, keyMatrix);

        // then
        assertEquals("POH", cipherText);
    }

    @Test
    void documentedEncryptExampleAndSmallestBlockHaveExpectedOutput() {
        // Source preconditions: HillCipher.java lines 28-32 normalize input and validate
        // the matrix; lines 38-54 transform each block and pad an incomplete final block.
        HillCipher cipher = new HillCipher();
        int[][] exampleKey = {{3, 3}, {2, 5}};
        int[][] smallestKey = {{1}};

        assertEquals("HIAT", cipher.encrypt("HELP", exampleKey));
        assertEquals("A", cipher.encrypt("A", smallestKey));
    }

    @Test
    void hillCipherDecryptTest() {
        // given
        String cipherText = "POH"; // Ciphertext message
        int[][] inverseKeyMatrix = {{8, 5, 10}, {21, 8, 21}, {21, 12, 8}}; // Decryption (inverse key) matrix

        // when
        String plainText = hillCipher.decrypt(cipherText, inverseKeyMatrix);

        // then
        assertEquals("ACT", plainText);
    }
}
