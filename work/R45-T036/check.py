
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "work" / "R45-T036" / "evidence.txt"


def run_command(command):
    return subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True
    )


def main():
    evidence = [
        f"Platform: {platform.platform()}",
        f"Python: {sys.version}",
    ]

    for name, command in [
        ("Java", ["java", "-version"]),
        ("Maven", ["mvn", "-version"]),
    ]:
        result = run_command(command)
        evidence.append(f"\n{name}:\n{result.stdout}{result.stderr}")

        if result.returncode != 0:
            EVIDENCE.write_text("\n".join(evidence), encoding="utf-8")
            print(f"{name} version check failed.")
            sys.exit(result.returncode)

    print("Running: mvn test")
    result = run_command(["mvn", "test"])
    output = result.stdout + result.stderr
    print(output)

    reports = ROOT / "target" / "surefire-reports"
    total = 0

    for report in reports.glob("TEST-*.xml"):
        root = ET.parse(report).getroot()
        total += int(root.attrib.get("tests", 0))

    evidence.extend([
        "\nCommand: mvn test",
        output,
        f"\nTotal tests reported: {total}",
        f"Maven exit code: {result.returncode}",
        "\nFixtures verified by StrandSortTest.java:",
        "[3, 1, 2] -> [1, 2, 3]",
        "[2, 2, 1] -> [1, 2, 2]",
        "[1, 2, 3] -> [1, 2, 3]",
        "[3, 2, 1] -> [1, 2, 3]",
        "[] -> []",
        "[7] -> [7]",
    ])

    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text("\n".join(evidence), encoding="utf-8")

    if result.returncode != 0 or total == 0:
        print("CHECK FAILED")
        sys.exit(result.returncode or 1)

    print(f"CHECK PASSED: {total} tests reported.")


if __name__ == "__main__":
    main()
