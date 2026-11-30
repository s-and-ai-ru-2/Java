import com.thealgorithms.geometry.GrahamScan;
import com.thealgorithms.geometry.Point;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Small in-process scaling experiment; compilation and process startup are outside timing. */
public final class GrahamScanExperiment {
    private static final int REPETITIONS = 5;
    private static final int[] SIZES = {128, 512, 2048};
    private static final long SEED = 39036L;

    private GrahamScanExperiment() {}

    public static void main(String[] args) {
        System.out.println("{\"seed\":" + SEED + ",\"repetitions\":" + REPETITIONS + ",\"sizes\":[");
        for (int sizeIndex = 0; sizeIndex < SIZES.length; sizeIndex++) {
            int size = SIZES[sizeIndex];
            Point[] base = points(size, SEED + size);
            List<Long> timings = new ArrayList<>();
            String expectedHull = null;
            for (int repetition = 0; repetition < REPETITIONS; repetition++) {
                Point[] fresh = Arrays.copyOf(base, base.length);
                long start = System.nanoTime();
                GrahamScan scan = new GrahamScan(fresh);
                long elapsed = System.nanoTime() - start;
                timings.add(elapsed);
                String result = scan.hull().toString();
                checkHull(base, result, scan);
                if (expectedHull == null) {
                    expectedHull = result;
                } else if (!expectedHull.equals(result)) {
                    throw new AssertionError("Non-deterministic hull at size " + size);
                }
            }
            long[] sorted = timings.stream().mapToLong(Long::longValue).sorted().toArray();
            long median = sorted[sorted.length / 2];
            System.out.print("{\"n\":" + size + ",\"median_ns\":" + median + ",\"min_ns\":" + sorted[0]
                    + ",\"max_ns\":" + sorted[sorted.length - 1] + ",\"hull_size\":"
                    + expectedHull.substring(1, expectedHull.length() - 1).split("\\), ").length + "}");
            System.out.println(sizeIndex + 1 == SIZES.length ? "" : ",");
        }
        System.out.println("]}");
    }

    private static Point[] points(int size, long seed) {
        Random random = new Random(seed);
        Set<Point> unique = new HashSet<>();
        while (unique.size() < size) {
            unique.add(new Point(random.nextInt(20_001) - 10_000, random.nextInt(20_001) - 10_000));
        }
        return unique.toArray(Point[]::new);
    }

    private static void checkHull(Point[] points, String renderedHull, GrahamScan scan) {
        Set<Point> input = new HashSet<>(Arrays.asList(points));
        List<Point> hull = new ArrayList<>();
        scan.hull().forEach(hull::add);
        if (hull.size() < 3) {
            throw new AssertionError("Random fixture unexpectedly has fewer than three hull points: " + renderedHull);
        }
        if (!input.containsAll(hull)) {
            throw new AssertionError("Hull includes a point absent from its input");
        }
        for (int i = 0; i < hull.size(); i++) {
            Point start = hull.get(i);
            Point end = hull.get((i + 1) % hull.size());
            for (Point point : points) {
                if (Point.orientation(start, end, point) < 0) {
                    throw new AssertionError("Input point lies outside the returned convex hull");
                }
            }
        }
    }
}
