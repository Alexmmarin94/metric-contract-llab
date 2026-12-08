"""Run the paired development matrix and optionally export every cell."""

import argparse
import json
from pathlib import Path

from .simulation import SEEDS, State, aggregate, cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jsonl", type=Path, help="Write one record per paired cell and control.")
    parser.add_argument("--summary", type=Path, help="Write counts by mode, family and scenario.")
    args = parser.parse_args()
    rows = list(cells())
    for name, group in (
        ("Deployment states", [row for row in rows if row["state"] != State.SHARED_POLICY_ERROR]),
        ("Shared policy error", [row for row in rows if row["state"] == State.SHARED_POLICY_ERROR]),
    ):
        print(name)
        for row in aggregate(group, ("mode",)):
            print(
                f"  {row['mode']:25} useful {row['useful']:4}/{row['answerable']:<4}  "
                f"silent {row['silent_error']:4}/{row['definitive']:<4} definitive  "
                f"decision flips {row['decision_flip']}"
            )
    if args.jsonl:
        with args.jsonl.open("w", encoding="utf-8") as output:
            for row in rows:
                output.write(json.dumps(row, sort_keys=True) + "\n")
    if args.summary:
        result = {
            "seeds": SEEDS,
            "by_mode_state_family": aggregate(rows, ("mode", "state", "family")),
            "by_mode_state": aggregate(rows, ("mode", "state")),
            "by_mode_regime": aggregate(rows, ("mode", "regime")),
        }
        args.summary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
