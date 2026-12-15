"""Check tracked DTB MU-plugin PHP files without executing them."""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCOPE = "drywalltoolbox/wp/wp-content/mu-plugins"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--php", default="php", help="PHP CLI executable")
    parser.add_argument("--require-version", help="Required PHP major.minor version")
    parser.add_argument("--file", action="append", type=Path, help="Check an explicit file instead of the tracked tree")
    args = parser.parse_args()
    try:
        version = subprocess.check_output(
            [args.php, "-r", 'echo PHP_MAJOR_VERSION . "." . PHP_MINOR_VERSION;'],
            text=True, cwd=ROOT,
        ).strip()
        if args.require_version and version != args.require_version:
            parser.error(f"PHP {args.require_version} required, found {version}")
        if args.file:
            paths = [p if p.is_absolute() else ROOT / p for p in args.file]
        else:
            raw = subprocess.check_output(
                ["git", "ls-files", "-z", "--", f"{SCOPE}/*.php"], cwd=ROOT,
            )
            paths = [ROOT / os.fsdecode(p) for p in raw.split(b"\0") if p]
        if not paths:
            parser.error("No PHP files selected")
        failures = 0
        for path in paths:
            try:
                with path.open("rb") as stream:
                    prefix = stream.read(6)
                if len(prefix) < 6 or prefix[:5] != b"<?php" or prefix[5:] not in b" \t\r\n":
                    print(f"FAIL {path}: expected PHP opening tag at byte zero", file=sys.stderr)
                    failures += 1
                    continue
                result = subprocess.run(
                    [args.php, "-l", str(path)], capture_output=True, text=True,
                    errors="replace", cwd=ROOT, check=False,
                )
                if result.returncode:
                    line = re.search(r"\bon line (\d+)", result.stdout + result.stderr)
                    location = f" at line {line[1]}" if line else ""
                    print(f"FAIL {path}: PHP lint failed{location}", file=sys.stderr)
                    failures += 1
            except OSError as exc:
                print(f"FAIL {path}: {exc.strerror}", file=sys.stderr)
                failures += 1
        print(f"PHP {version}: checked {len(paths)} files, {failures} failed")
        return 1 if failures else 0
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Unable to run PHP or Git: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
