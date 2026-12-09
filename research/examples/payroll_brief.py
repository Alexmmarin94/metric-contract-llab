"""Check annotated draft claims against the reported edition of a payroll series."""

import argparse
from datetime import date, timedelta
import json
from pathlib import Path


def monthly_change(edition, month, scale):
    first_day = date.fromisoformat(f"{month}-01")
    previous_month = (first_day - timedelta(days=1)).isoformat()[:7]
    levels = edition["levels"]
    return (levels[month] - levels[previous_month]) * scale


def check_claim(claim, editions, series):
    required = claim["required_edition"]
    evidence = editions[required]
    months = claim["months"]
    if len(months) not in (1, 2):
        raise ValueError(f"{claim['id']} needs one month or two months to compare")
    amounts = [
        monthly_change(evidence, month, series["scale"])
        for month in months
    ]
    expected = amounts[0] - sum(amounts[1:])
    quoted_amounts = [
        monthly_change(editions[quoted_edition], month, series["scale"])
        for month, quoted_edition in zip(months, claim["quoted_editions"], strict=True)
    ]
    result = {
        "id": claim["id"],
        "sentence": claim["sentence"],
        "reported": claim["reported"],
        "required_edition": required,
        "evidence_url": evidence["source"],
    }
    if claim["unit"] != series["unit"]:
        return result | {
            "status": "unsupported_unit",
            "requested_unit": claim["unit"],
            "available_unit": series["unit"],
        }
    if any(quoted != required for quoted in claim["quoted_editions"]):
        return result | {
            "status": "mixed_editions",
            "quoted_monthly_values": quoted_amounts,
            "same_edition_monthly_values": amounts,
            "expected": expected,
        }
    return result | {
        "status": "supported" if claim["reported"] == expected else "wrong_value",
        "expected": expected,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON with approved editions and annotated claims")
    args = parser.parse_args()
    evidence = json.loads(args.input.read_text(encoding="utf-8"))
    if not evidence["claims"]:
        parser.error("Provide at least one annotated claim.")
    results = [
        check_claim(claim, evidence["editions"], evidence["series"])
        for claim in evidence["claims"]
    ]
    print(json.dumps(results, indent=2))
    return int(any(result["status"] != "supported" for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
