#!/usr/bin/env python3
"""Run focused R45-T014 tests and preserve reproducible evidence per run."""
import csv
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import re
from collections import deque
from pathlib import Path

TASK_DIR = Path(__file__).resolve().parent
ROOT = TASK_DIR.parents[1]
SEED = 450140059
MIN_RANDOM_CASES = 100


def fail(message):
    raise SystemExit("CHECK FAILED: " + message)


def bfs(vertices, edges, start):
    graph = [[] for _ in range(vertices)]
    for left, right in edges:
        graph[left].append(right)
        if left != right:
            graph[right].append(left)
    seen = [False] * vertices
    seen[start] = True
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if not seen[neighbor]:
                seen[neighbor] = True
                queue.append(neighbor)
    return seen


def parse_edges(value):
    if not value:
        return []
    return [tuple(map(int, item.split("-"))) for item in value.split(";")]


def parse_bools(value):
    return [part.strip() == "true" for part in value.strip("[]").split(",") if part.strip()]


def parse_ints(value):
    return [int(part.strip()) for part in value.strip("[]").split(",") if part.strip()]


def versions(run_dir, env):
    lines = ["python: " + platform.python_version(), "platform: " + platform.platform()]
    for name, command in (("java", ["java", "-version"]), ("maven", ["mvn", "-version"])):
        result = subprocess.run(command, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        lines.append(name + ":\n" + result.stdout.strip())
        if result.returncode:
            fail(name + " version command failed")
    (run_dir / "tool_versions.txt").write_text("\n\n".join(lines) + "\n", encoding="utf-8")


def verify_boundary_evidence(path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    if not rows:
        fail("boundary evidence is empty")
    for row in rows:
        if row["status"] != "PASS" or row["expected"] != row["actual_first"] or row["expected"] != row["actual_fresh"]:
            fail("boundary case failed: " + row["case"])
        if row["adj"] != row["adj_after"]:
            fail("adjacency mutation detected: " + row["case"])
    return len(rows)


def verify_invariant_evidence(path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    random_rows = [row for row in rows if row["case"].startswith("seed_")]
    if len(random_rows) < MIN_RANDOM_CASES:
        fail(f"expected at least {MIN_RANDOM_CASES} random cases; got {len(random_rows)}")
    for row in rows:
        if int(row["seed"]) != SEED:
            fail("unexpected seed in " + row["case"])
        vertices = int(row["vertices"])
        expected = bfs(vertices, parse_edges(row["edges"]), int(row["start"]))
        actual = parse_ints(row["visits"])
        recorded_expected = parse_bools(row["reachable"])
        if expected != recorded_expected:
            fail("independent BFS disagrees with recorded reachability: " + row["case"])
        wanted_visits = [1 if reached else 0 for reached in expected]
        if actual != wanted_visits:
            fail("visit invariant failed: " + row["case"])
    cycle = next((row for row in rows if row["case"] == "cycle_A_B_C_isolated_D"), None)
    if cycle is None or parse_ints(cycle["visits"]) != [1, 1, 1, 0]:
        fail("required A-B-C cycle / isolated D fixture missing or failed")
    return len(rows), len(random_rows)


def main():
    mvn = shutil.which("mvn")
    if mvn is None:
        fail("Maven not found on PATH")
    run_id = time.strftime("run_%Y%m%dT%H%M%S") + f"_{os.getpid()}"
    run_dir = TASK_DIR / run_id
    run_dir.mkdir()  # Unique directory; prior evidence is never removed or overwritten.

    env = dict(os.environ)
    env["R45_EVIDENCE_DIR"] = str(run_dir)
    versions(run_dir, env)
    command = [
        mvn, "-B", "test",
        "-Dtest=BipartiteGraphDFSBoundaryTest,BipartiteGraphDFSInvariantTest",
        "-Dsurefire.failIfNoSpecifiedTests=false",
        "-Djacoco.destFile=" + str(run_dir / "jacoco.exec"),
    ]
    (run_dir / "command.txt").write_text(" ".join(command) + "\n", encoding="utf-8")
    result = subprocess.run(command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (run_dir / "mvn_output.txt").write_text(result.stdout, encoding="utf-8")

    class_results = re.findall(
        r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+),.*-- in "
        r"com\.thealgorithms\.datastructures\.graphs\.BipartiteGraphDFS\w+",
        result.stdout,
    )
    tests = sum(int(row[0]) for row in class_results)
    failures = sum(int(row[1]) + int(row[2]) for row in class_results)
    skipped = sum(int(row[3]) for row in class_results)
    boundary_path = run_dir / "evidence_cases.tsv"
    invariant_path = run_dir / "invariant_cases.tsv"
    if result.returncode or tests == 0 or failures:
        fail(f"focused Maven run failed: exit={result.returncode}, tests={tests}, failures={failures}")
    boundary_cases = verify_boundary_evidence(boundary_path)
    invariant_cases, random_cases = verify_invariant_evidence(invariant_path)
    mutation_path = run_dir / "mutation_result.txt"
    if not mutation_path.exists() or "PASS:" not in mutation_path.read_text(encoding="utf-8"):
        fail("deliberate broken-invariant mutation was not detected")

    summary = {
        "task": "R45-T014",
        "run_id": run_id,
        "command": " ".join(command),
        "test_count": tests,
        "failures_and_errors": failures,
        "skipped": skipped,
        "boundary_cases": boundary_cases,
        "invariant_cases": invariant_cases,
        "seed": SEED,
        "random_cases": random_cases,
        "mutation": "PASS: duplicate-entry invariant rejected the bounded broken-guard mutant",
        "result": "PASS",
    }
    (run_dir / "results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
