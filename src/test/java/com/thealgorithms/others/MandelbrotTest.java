package com.thealgorithms.others;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.awt.Color;
import java.awt.image.BufferedImage;
import org.junit.jupiter.api.Test;

class MandelbrotTest {

    @Test
    void testBlackAndWhiteFixturesAndNeighboringInputs() {
        BufferedImage blackAndWhiteImage = Mandelbrot.getImage(800, 600, -0.6, 0, 3.2, 50, false);

        assertEquals(800, blackAndWhiteImage.getWidth());
        assertEquals(600, blackAndWhiteImage.getHeight());

        // Source anchor (Mandelbrot.java:35): pixel (0, 0) maps to (-2.2, -1.2), diverges at step 0 -> white
        assertEquals(new Color(255, 255, 255).getRGB(), blackAndWhiteImage.getRGB(0, 0));

        // Source anchor (Mandelbrot.java:38): pixel (400, 300) maps to (-0.6, 0.0), stays bounded -> black
        assertEquals(new Color(0, 0, 0).getRGB(), blackAndWhiteImage.getRGB(400, 300));

        // Neighboring derived input (1, 0): figureX = -0.6 + (1.0/800 - 0.5)*3.2 = -2.196, figureY = -1.2
        // Step 0 yields a = 1.186416, b = 4.0704 (a^2 + b^2 > 4) -> diverges immediately, distance = 0.0 -> white
        assertEquals(new Color(255, 255, 255).getRGB(), blackAndWhiteImage.getRGB(1, 0));

        // Neighboring derived input (401, 300): figureX = -0.596, figureY = 0.0 -> bounded inside cardioid -> black
        assertEquals(new Color(0, 0, 0).getRGB(), blackAndWhiteImage.getRGB(401, 300));
    }

    @Test
    void testColoredFixturesAndNeighboringInputs() {
        BufferedImage coloredImage = Mandelbrot.getImage(800, 600, -0.6, 0, 3.2, 50, true);

        // Source anchor (Mandelbrot.java:44): pixel (0, 0) diverges at step 0 (distance = 0.0, hue = 0) -> red
        assertEquals(new Color(255, 0, 0).getRGB(), coloredImage.getRGB(0, 0));

        // Source anchor (Mandelbrot.java:47): pixel (400, 300) stays bounded (distance = 1.0) -> black
        assertEquals(new Color(0, 0, 0).getRGB(), coloredImage.getRGB(400, 300));

        // Neighboring derived input (1, 0): diverges at step 0 (distance = 0.0, hue = 0) -> red
        assertEquals(new Color(255, 0, 0).getRGB(), coloredImage.getRGB(1, 0));

        // Neighboring derived input (401, 300): stays bounded (distance = 1.0) -> black
        assertEquals(new Color(0, 0, 0).getRGB(), coloredImage.getRGB(401, 300));
    }

    @Test
    void testInvalidDimensionsAndMaxStepThrow() {
        assertThrows(IllegalArgumentException.class, () -> Mandelbrot.getImage(0, 10, -0.6, 0, 3.2, 50, false));
        assertThrows(IllegalArgumentException.class, () -> Mandelbrot.getImage(10, 0, -0.6, 0, 3.2, 50, false));
        assertThrows(IllegalArgumentException.class, () -> Mandelbrot.getImage(10, 10, -0.6, 0, 3.2, 0, false));
    }
}
