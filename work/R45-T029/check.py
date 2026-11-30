#!/usr/bin/env python3
"""Focused verification and scaling runner for R45-T029 (StrassenMatrixMultiplication.multiply)."""

from __future__ import annotations

import json
import os
import statistics
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
SOURCE_FILE = REPO_ROOT / "src/main/java/com/thealgorithms/divideandconquer/StrassenMatrixMultiplication.java"
SUREFIRE_XML = REPO_ROOT / "target/surefire-reports/TEST-com.thealgorithms.divideandconquer.StrassenMatrixMultiplicationTest.xml"
RESULTS_FILE = WORK_DIR / "results.json"

SIZES = [16, 32, 64]
REPETITIONS = 5
BASE_SEED = 2601010381


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    jdk21_home = Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home")
    if jdk21_home.exists():
        env.setdefault("JAVA_HOME", str(jdk21_home))
    extra_paths = [
        "/opt/homebrew/opt/openjdk@21/bin",
        "/opt/homebrew/opt/maven/bin",
    ]
    existing = [p for p in extra_paths if Path(p).exists()]
    if existing:
        env["PATH"] = ":".join(existing) + ":" + env.get("PATH", "")
    return env


def run_cmd(cmd: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def run_maven_tests(env: dict[str, str]) -> tuple[list[str], dict[str, int]]:
    base_cmd = ["mvn", "test", "-Dtest=StrassenMatrixMultiplicationTest"]
    local_m2 = Path.home() / ".m2" / "repository"
    if local_m2.exists():
        base_cmd.append(f"-Dmaven.repo.local={local_m2}")
    if (local_m2 / "org/junit/jupiter/junit-jupiter").exists():
        base_cmd.append("-o")

    proc = run_cmd(base_cmd, env)
    cmd_used = list(base_cmd)
    if proc.returncode != 0 and "SurefireBooterForkException" in (proc.stdout + proc.stderr):
        cmd_used = base_cmd + ["-DforkCount=0"]
        proc = run_cmd(cmd_used, env)

    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise AssertionError(f"Maven test command failed with exit code {proc.returncode}: {' '.join(cmd_used)}")

    if not SUREFIRE_XML.exists():
        raise AssertionError(f"Expected Surefire report not found: {SUREFIRE_XML}")

    root = ET.parse(SUREFIRE_XML).getroot()
    counts = {
        "tests": int(root.attrib["tests"]),
        "failures": int(root.attrib["failures"]),
        "errors": int(root.attrib["errors"]),
        "skipped": int(root.attrib["skipped"]),
    }
    if counts["tests"] <= 0:
        raise AssertionError(f"Expected nonzero test count, got {counts['tests']}")
    if counts["failures"] != 0 or counts["errors"] != 0:
        raise AssertionError(f"JUnit reported failures/errors: {counts}")

    test_names = [tc.attrib.get("name", "") for tc in root.findall("testcase")]
    if "testR45T029FixturesAndScalingCorrectness" not in test_names:
        raise AssertionError(
            f"Expected testR45T029FixturesAndScalingCorrectness in Surefire report, found {test_names}"
        )

    return cmd_used, counts


def run_fixtures_and_scaling(env: dict[str, str]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    java_src = """
import com.thealgorithms.divideandconquer.StrassenMatrixMultiplication;
import java.util.Arrays;
import java.util.Random;

public class MeasureR45T029 {
    private static int[][] naiveMultiply(int[][] a, int[][] b) {
        int n = a.length;
        int[][] c = new int[n][n];
        for (int i = 0; i < n; i++) {
            for (int k = 0; k < n; k++) {
                int aik = a[i][k];
                for (int j = 0; j < n; j++) {
                    c[i][j] += aik * b[k][j];
                }
            }
        }
        return c;
    }

    private static int[][] randomMatrix(int n, Random rng) {
        int[][] m = new int[n][n];
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                m[i][j] = rng.nextInt(21) - 10;
            }
        }
        return m;
    }

    public static void main(String[] args) {
        StrassenMatrixMultiplication smm = new StrassenMatrixMultiplication();

        // 1. Required fixtures (1x1 and zero-containing 2x2)
        int[][] f1 = smm.multiply(new int[][]{{7}}, new int[][]{{6}});
        int[][] f1Exp = new int[][]{{42}};
        System.out.println("FIXTURE\\t1x1\\t" + Arrays.deepToString(f1Exp) + "\\t" + Arrays.deepToString(f1) + "\\t" + Arrays.deepEquals(f1Exp, f1));

        int[][] f2 = smm.multiply(new int[][]{{0, 2}, {3, 0}}, new int[][]{{4, 0}, {0, 5}});
        int[][] f2Exp = new int[][]{{0, 10}, {12, 0}};
        System.out.println("FIXTURE\\tzero_containing_2x2\\t" + Arrays.deepToString(f2Exp) + "\\t" + Arrays.deepToString(f2) + "\\t" + Arrays.deepEquals(f2Exp, f2));

        int[][] f3 = smm.multiply(new int[][]{{0, 0}, {0, 0}}, new int[][]{{1, 2}, {3, 4}});
        int[][] f3Exp = new int[][]{{0, 0}, {0, 0}};
        System.out.println("FIXTURE\\tall_zeros_2x2\\t" + Arrays.deepToString(f3Exp) + "\\t" + Arrays.deepToString(f3) + "\\t" + Arrays.deepEquals(f3Exp, f3));

        // 2. Warmup outside timed measurements (separates JIT/startup from algorithm work)
        Random warmRng = new Random(1L);
        for (int w = 0; w < 3; w++) {
            smm.multiply(randomMatrix(16, warmRng), randomMatrix(16, warmRng));
        }

        // 3. Scaling runs: 3 increasing sizes, 5 repetitions each, fixed seeds, fresh inputs
        int[] sizes = {16, 32, 64};
        long baseSeed = 2601010381L;
        for (int n : sizes) {
            for (int rep = 0; rep < 5; rep++) {
                long seed = baseSeed + n * 100L + rep;
                Random rng = new Random(seed);
                int[][] a = randomMatrix(n, rng);
                int[][] b = randomMatrix(n, rng);

                long start = System.nanoTime();
                int[][] actual = smm.multiply(a, b);
                long elapsedNs = System.nanoTime() - start;

                // Correctness verified outside the timed interval
                int[][] expected = naiveMultiply(a, b);
                boolean ok = Arrays.deepEquals(expected, actual);
                System.out.println("RUN\\t" + n + "\\t" + rep + "\\t" + seed + "\\t" + elapsedNs + "\\t" + ok);
            }
        }
    }
}
"""
    with tempfile.TemporaryDirectory() as tmpdir:
        java_file = Path(tmpdir) / "MeasureR45T029.java"
        java_file.write_text(java_src, encoding="utf-8")
        proc = run_cmd(
            ["java", "-cp", str(REPO_ROOT / "target/classes"), str(java_file)],
            env,
        )
        if proc.returncode != 0:
            sys.stderr.write(proc.stdout)
            sys.stderr.write(proc.stderr)
            raise AssertionError(f"Measurement harness failed with exit code {proc.returncode}")

    fixtures: list[dict[str, object]] = []
    runs_by_size: dict[int, list[dict[str, object]]] = {s: [] for s in SIZES}

    for line in proc.stdout.strip().splitlines():
        parts = line.split("\t")
        if parts[0] == "FIXTURE":
            _, name, expected_s, actual_s, passed_s = parts
            passed = passed_s == "true"
            fixtures.append(
                {
                    "name": name,
                    "expected": expected_s,
                    "actual": actual_s,
                    "passed": passed,
                }
            )
            if not passed:
                raise AssertionError(f"Fixture {name} failed: expected {expected_s}, got {actual_s}")
        elif parts[0] == "RUN":
            _, n_s, rep_s, seed_s, ns_s, ok_s = parts
            n_val = int(n_s)
            ok = ok_s == "true"
            if not ok:
                raise AssertionError(f"Correctness check failed for n={n_val}, rep={rep_s}, seed={seed_s}")
            runs_by_size[n_val].append(
                {
                    "rep": int(rep_s),
                    "seed": int(seed_s),
                    "elapsed_ns": int(ns_s),
                    "correct": ok,
                }
            )

    scaling_summary: list[dict[str, object]] = []
    for n_val in SIZES:
        reps = runs_by_size[n_val]
        if len(reps) != REPETITIONS:
            raise AssertionError(f"Expected {REPETITIONS} repetitions for n={n_val}, got {len(reps)}")
        timings_ns = [int(r["elapsed_ns"]) for r in reps]
        k = n_val.bit_length() - 1
        scalar_mults = 7 ** k
        recursive_calls = (7 ** (k + 1) - 1) // 6
        scaling_summary.append(
            {
                "n": n_val,
                "repetitions": REPETITIONS,
                "median_ns": int(statistics.median(timings_ns)),
                "min_ns": min(timings_ns),
                "max_ns": max(timings_ns),
                "range_ns": max(timings_ns) - min(timings_ns),
                "base_1x1_scalar_multiplications": scalar_mults,
                "total_multiply_calls": recursive_calls,
                "all_correct": all(bool(r["correct"]) for r in reps),
                "runs": reps,
            }
        )

    return fixtures, scaling_summary


def collect_tool_versions(env: dict[str, str]) -> dict[str, str]:
    java_proc = run_cmd(["java", "-version"], env)
    mvn_proc = run_cmd(["mvn", "-version"], env)
    py_proc = run_cmd([sys.executable, "--version"], env)
    return {
        "java": (java_proc.stderr or java_proc.stdout).strip(),
        "maven": mvn_proc.stdout.strip().splitlines()[0] if mvn_proc.stdout.strip() else "",
        "python": (py_proc.stdout or py_proc.stderr).strip(),
    }


def main() -> int:
    env = build_env()
    maven_cmd, surefire_counts = run_maven_tests(env)
    fixtures, scaling_summary = run_fixtures_and_scaling(env)
    tool_versions = collect_tool_versions(env)

    payload = {
        "task": "R45-T029",
        "target_file": "src/main/java/com/thealgorithms/divideandconquer/StrassenMatrixMultiplication.java",
        "test_file": "src/test/java/com/thealgorithms/divideandconquer/StrassenMatrixMultiplicationTest.java",
        "maven_command": " ".join(maven_cmd),
        "surefire_counts": surefire_counts,
        "complexity_statement": {
            "input_size_variable": "n (side length of n x n power-of-2 square matrices)",
            "theoretical_worst_case": "Theta(n^log2(7)) ~= O(n^2.8074) time from T(n) = 7*T(n/2) + Theta(n^2); O(n^2) auxiliary space",
            "observed_scaling_note": (
                "Measured in-process after JVM warmup across n in {16, 32, 64} (5 seeded repetitions each); "
                "base 1x1 multiplications scale exactly 7x per doubling (2401 -> 16807 -> 117649), "
                "while wall-clock median/range reflects JVM allocation and GC overhead on small sizes."
            ),
        },
        "fixtures": fixtures,
        "scaling": scaling_summary,
        "tool_versions": tool_versions,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    summary_str = ", ".join(
        f"n={s['n']}: median={s['median_ns']}ns (range {s['min_ns']}..{s['max_ns']}ns, scalar_mults={s['base_1x1_scalar_multiplications']})"
        for s in scaling_summary
    )
    print(f"R45-T029 check passed: {surefire_counts['tests']} JUnit tests; {summary_str}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        sys.stderr.write(f"CHECK FAILED: {exc}\n")
        sys.exit(1)
