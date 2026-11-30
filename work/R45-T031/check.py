import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = Path(__file__).resolve().parent


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    versions = []
    commands = [
        ["java", "-version"],
        ["mvn", "-version"],
        ["python3", "--version"],
    ]

    for command in commands:
        result = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        output = result.stdout + result.stderr
        versions.append(f"$ {' '.join(command)}\n{output}")

        if result.returncode != 0:
            print(output)
            return result.returncode

    (EVIDENCE / "tool_versions.txt").write_text(
        "\n".join(versions),
        encoding="utf-8",
    )

    command = ["mvn", "test"]
    print("Running native Maven test suite...\n")

    result = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    print(result.stdout)

    (EVIDENCE / "results.txt").write_text(
        f"$ {' '.join(command)}\n"
        f"{result.stdout}\n"
        f"Exit code: {result.returncode}\n",
        encoding="utf-8",
    )

    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
