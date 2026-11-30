#!/usr/bin/env python3
"""Focused verification runner for R45-T016 (Mandelbrot refactor)."""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK_DIR = pathlib.Path(__file__).resolve().parent
JDK21_HOME = pathlib.Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home")


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    if JDK21_HOME.exists():
        env["JAVA_HOME"] = str(JDK21_HOME)
        env["PATH"] = f"{JDK21_HOME / 'bin'}:{env.get('PATH', '')}"
    return env


def run_cmd(cmd: list[str], env: dict[str, str], cwd: pathlib.Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True)


def main() -> int:
    env = build_env()
    mvn_cmd = ["mvn", "-B", "test", "-Dtest=MandelbrotTest"]
    mvn_res = run_cmd(mvn_cmd, env)
    if mvn_res.returncode != 0:
        sys.stderr.write(mvn_res.stdout)
        sys.stderr.write(mvn_res.stderr)
        raise SystemExit(mvn_res.returncode)

    match = re.search(r"Tests run:\s*(\d+),\s*Failures:\s*(\d+),\s*Errors:\s*(\d+),\s*Skipped:\s*(\d+)", mvn_res.stdout)
    if not match:
        raise RuntimeError("Could not parse Surefire summary from mvn test output")
    tests_run, failures, errors, skipped = (int(x) for x in match.groups())
    if tests_run <= 0 or failures != 0 or errors != 0:
        raise RuntimeError(f"Unexpected JUnit summary: run={tests_run}, failures={failures}, errors={errors}")

    struct_res = run_cmd([sys.executable, ".github/workflows/scripts/check_structure.py"], env)
    if struct_res.returncode != 0:
        sys.stderr.write(struct_res.stdout + struct_res.stderr)
        raise SystemExit(struct_res.returncode)

    probe_src = """
import com.thealgorithms.others.Mandelbrot;
import java.awt.Color;
import java.awt.image.BufferedImage;

public class ProbeR45T016 {
    public static void main(String[] args) {
        BufferedImage bw = Mandelbrot.getImage(800, 600, -0.6, 0, 3.2, 50, false);
        BufferedImage col = Mandelbrot.getImage(800, 600, -0.6, 0, 3.2, 50, true);
        int[][] cases = {
            {0, 0, 0, new Color(255, 255, 255).getRGB(), bw.getRGB(0, 0)},
            {400, 300, 0, new Color(0, 0, 0).getRGB(), bw.getRGB(400, 300)},
            {1, 0, 0, new Color(255, 255, 255).getRGB(), bw.getRGB(1, 0)},
            {401, 300, 0, new Color(0, 0, 0).getRGB(), bw.getRGB(401, 300)},
            {0, 0, 1, new Color(255, 0, 0).getRGB(), col.getRGB(0, 0)},
            {400, 300, 1, new Color(0, 0, 0).getRGB(), col.getRGB(400, 300)},
            {1, 0, 1, new Color(255, 0, 0).getRGB(), col.getRGB(1, 0)},
            {401, 300, 1, new Color(0, 0, 0).getRGB(), col.getRGB(401, 300)}
        };
        for (int[] c : cases) {
            System.out.println(c[0] + "," + c[1] + "," + c[2] + "," + c[3] + "," + c[4]);
            if (c[3] != c[4]) {
                System.err.println("Mismatch at (" + c[0] + "," + c[1] + ") mode=" + c[2]);
                System.exit(1);
            }
        }
    }
}
"""
    fixtures = []
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = pathlib.Path(tmpdir)
        java_file = tmp / "ProbeR45T016.java"
        java_file.write_text(probe_src, encoding="utf-8")
        cp = f"{REPO_ROOT / 'target' / 'classes'}{os.pathsep}{tmp}"
        comp = run_cmd(["javac", "-d", str(tmp), "-cp", str(REPO_ROOT / "target" / "classes"), str(java_file)], env, cwd=tmp)
        if comp.returncode != 0:
            raise RuntimeError(f"javac failed:\n{comp.stderr}")
        runp = run_cmd(["java", "-Djava.awt.headless=true", "-cp", cp, "ProbeR45T016"], env, cwd=tmp)
        if runp.returncode != 0:
            raise RuntimeError(f"Probe failed:\n{runp.stdout}\n{runp.stderr}")
        for line in runp.stdout.strip().splitlines():
            x, y, mode, expected, actual = (int(v) for v in line.split(","))
            fixtures.append({
                "x": x,
                "y": y,
                "useDistanceColorCoding": bool(mode),
                "expectedRGB": expected,
                "actualRGB": actual,
                "passed": expected == actual,
            })

    java_ver = run_cmd(["java", "-version"], env)
    mvn_ver = run_cmd(["mvn", "-version"], env)
    results = {
        "task": "R45-T016",
        "target": "src/main/java/com/thealgorithms/others/Mandelbrot.java",
        "refactoredOperation": "mapImageToFigureCoordinate (pixel-to-complex-plane coordinate mapping)",
        "preconditionSourceLines": {
            "imageWidthPositive": 76,
            "imageHeightPositive": 80,
            "maxStepPositive": 84,
            "anchorBlackAndWhite0_0": 35,
            "anchorBlackAndWhite400_300": 38,
            "anchorColored0_0": 44,
        },
        "command": " ".join(mvn_cmd),
        "junitSummary": {
            "testsRun": tests_run,
            "failures": failures,
            "errors": errors,
            "skipped": skipped,
        },
        "fixtures": fixtures,
        "toolVersions": {
            "python": sys.version.split()[0],
            "java": (java_ver.stderr or java_ver.stdout).splitlines()[0],
            "maven": mvn_ver.stdout.splitlines()[0],
        },
    }
    (WORK_DIR / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"R45-T016 OK: {tests_run} JUnit tests passed, {len(fixtures)}/{len(fixtures)} pixel fixtures verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
