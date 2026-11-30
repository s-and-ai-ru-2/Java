package com.thealgorithms.ciphers;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class AutokeyCipherTest {

    Autokey autokeyCipher = new Autokey();

    @Test
    void autokeyEncryptTest() {
        // given
        String plaintext = "MEET AT DAWN";
        String keyword = "QUEEN";

        // when
        String cipherText = autokeyCipher.encrypt(plaintext, keyword);

        // then
        assertEquals("CYIXNFHEPN", cipherText);
    }

    @Test
    void autokeyDecryptTest() {
        // given
        String ciphertext = "CYIX NF HEPN";
        String keyword = "QUEEN";

        // when
        String plainText = autokeyCipher.decrypt(ciphertext, keyword);

        // then
        assertEquals("MEETATDAWN", plainText);
    }

    // R45-T020: Mutation-resistant regression tests for Autokey.encrypt
    @Test
    void testR45T020SmallestValidInputEncrypt() {
        // Smallest valid input: single character plaintext, single character keyword
        // Autokey.java:15 - encrypt(plaintext, keyword)
        // Input: plaintext="A", keyword="A"
        // Extended key = "A" + "A" = "AA"; plainChar='A'(0), keyChar='A'(0); encryptedChar = (0+0)%26 + 'A' = 'A'
        // Precondition source line: Autokey.java:28 -> (plainChar - 'A' + keyChar - 'A') % 26 + 'A'
        String result = autokeyCipher.encrypt("A", "A");
        assertEquals("A", result, "Precondition line 28: (0+0)%26+'A'='A'");
    }

    @Test
    void testR45T020SmallestValidInputBoundaryLetter() {
        // Input: plaintext="Z", keyword="A"
        // extendedKey = "A"+"Z" = "AZ"; plainChar='Z'(25), keyChar='A'(0); (25+0)%26+'A'='Z'
        String result = autokeyCipher.encrypt("Z", "A");
        assertEquals("Z", result, "Precondition line 28: (25+0)%26+'A'='Z'");
    }

    @Test
    void testR45T020OrdinaryInputEncrypt() {
        // Ordinary input: plaintext="HI", keyword="B"
        // Extended key = "B"+"HI" = "BHI"
        // 'H'(7) + 'B'(1) = 8 -> 'I'
        // 'I'(8) + 'H'(7) = 15 -> 'P'
        // Expected: "IP"
        // Precondition source line 28: (plainChar-'A'+keyChar-'A')%26+'A'
        String result = autokeyCipher.encrypt("HI", "B");
        assertEquals("IP", result, "Precondition line 28: H+B=I, I+H=P");
    }

    @Test
    void testR45T020MutantDetection() {
        // Mutation: change % 26 to % 25 on line 28 -> would shift result for large letter sums
        // With original: 'Z'(25) + 'Z'(25) = 50 % 26 = 24 -> 'Y'
        // With mutant (% 25): 50 % 25 = 0 -> 'A'  (different!)
        // This assertion detects the mutant:
        String result = autokeyCipher.encrypt("Z", "Z");
        assertEquals("Y", result, "Precondition line 28: (25+25)%26+'A'='Y'; mutant with %25 would give 'A'");
    }

    @Test
    void testR45T020WrapAroundEncrypt() {
        // Input: plaintext="MEET AT DAWN", keyword="QUEEN" (existing fixture kept as regression)
        assertEquals("CYIXNFHEPN", autokeyCipher.encrypt("MEET AT DAWN", "QUEEN"));
    }
}
