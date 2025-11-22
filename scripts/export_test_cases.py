import argparse
import json
import os
from typing import Any, Dict, List

try:
    import pandas as pd  # type: ignore
except Exception:  # pragma: no cover
    pd = None  # Excel export optional


def load_cases(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of test cases")
    return data


def flatten_case(c: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "title": c.get("title"),
        "scenario_type": c.get("scenario_type"),
        "steps": "\n".join(c.get("steps", [])) if isinstance(c.get("steps"), list) else c.get("steps"),
        "data": json.dumps(c.get("data", {}), ensure_ascii=False),
        "expected_result": c.get("expected_result"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Export test cases to Excel/CSV")
    parser.add_argument("--file", default=os.path.join("output", "test_cases.json"))
    parser.add_argument("--out-xlsx", default=os.path.join("output", "test_cases.xlsx"))
    parser.add_argument("--out-csv", default=os.path.join("output", "test_cases.csv"))
    args = parser.parse_args()

    cases = load_cases(args.file)
    rows = [flatten_case(c) for c in cases]
    # Always write CSV (no external deps)
    import csv
    os.makedirs(os.path.dirname(args.out_csv), exist_ok=True)
    with open(args.out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["title","scenario_type","steps","data","expected_result"]) 
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    # Write Excel only if pandas is available
    if pd is not None:
        os.makedirs(os.path.dirname(args.out_xlsx), exist_ok=True)
        df = pd.DataFrame(rows)
        df.to_excel(args.out_xlsx, index=False)
        print(f"Wrote {len(rows)} cases to:\n- {args.out_xlsx}\n- {args.out_csv}")
    else:
        print(f"Wrote {len(rows)} cases to:\n- {args.out_csv}\n(Note: Install pandas to enable Excel export)")


if __name__ == "__main__":
    main()


