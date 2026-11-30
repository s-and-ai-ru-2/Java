package com.thealgorithms.strings;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.stream.Stream;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

class LongestCommonSubstringBoundaryTest {

    @ParameterizedTest(name = "boundary fixture {index}")
    @MethodSource("boundaries")
    void returnsTheLiteralExpectedSubstring(String a, String b, String expected) {
        assertEquals(expected, LongestCommonSubstring.longestCommonSubstring(a, b));
    }

    static Stream<Arguments> boundaries() {
        return Stream.of(
            Arguments.of(null, null, ""),
            Arguments.of(null, "a", ""),
            Arguments.of("a", null, ""),
            Arguments.of(null, "", ""),
            Arguments.of("", null, ""),
            Arguments.of("", "", ""),
            Arguments.of("", "a", ""),
            Arguments.of("a", "", ""),
            Arguments.of("a", "a", "a"),
            Arguments.of("a", "b", ""),
            Arguments.of("a", "A", ""),
            Arguments.of("abcdef", "zcdemf", "cde"),
            Arguments.of("abc", "ac", "a"),
            Arguments.of("abc", "abc", "abc"),
            Arguments.of("abXcd", "cdYab", "ab"),
            Arguments.of("aaaa", "aa", "aa"),
            Arguments.of("éa", "zé", "é"),
            Arguments.of("\uD83D\uDE00", "\uD83D\uDE01", "\uD83D"));
    }
}
