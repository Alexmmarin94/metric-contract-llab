"""Compare a real MetricFlow result with a hand-calculated contract expectation."""

import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

METRIC = "cohort_net_revenue"
EXPECTED = {"v1": 23_000, "v2": 28_000}
PROJECT = Path(__file__).resolve().parent / "project"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--required", choices=EXPECTED, required=True)
    parser.add_argument("--deployed", choices=EXPECTED, required=True)
    args = parser.parse_args()
    binaries = Path(sys.executable).parent
    with tempfile.TemporaryDirectory(prefix="metric-lab-native-") as directory:
        project = Path(directory) / "project"
        shutil.copytree(PROJECT, project)
        env = os.environ | {
            "DBT_PROFILES_DIR": str(project),
            "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
            "DBT_USE_COLORS": "false",
            "METRIC_LAB_DEPLOYED_REVISION": args.deployed,
        }
        csv_path = project / "answer.csv"
        cmds = (
            ("dbt", "build"),
            ("mf", "validate-configs"),
            ("mf", "query", "--metrics", METRIC, "--explain"),
            ("mf", "query", "--metrics", METRIC, "--csv", str(csv_path)),
        )
        for executable, *command in cmds:
            subprocess.run([str(binaries / executable), *command], cwd=project, env=env, check=True)
        with csv_path.open(encoding="utf-8", newline="") as output:
            result, = csv.DictReader(output)
    actual = int(result[METRIC])
    expected = EXPECTED[args.required]
    print(f"Required {args.required}, deployed {args.deployed}: expected {expected}, served {actual}.")
    return int(actual != expected)


if __name__ == "__main__":
    raise SystemExit(main())
