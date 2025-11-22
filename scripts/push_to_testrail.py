import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

# Ensure project root is importable when running as a script
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from integrations.testrail_client import TestRailClient, from_env


def load_cases(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of test cases")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Push generated test cases JSON to TestRail")
    parser.add_argument("--file", default=os.path.join("output", "test_cases.json"), help="Path to JSON file")
    parser.add_argument("--section-name", default=None, help="Name of section to create/use (optional)")
    parser.add_argument("--steps-field", default=os.getenv("TESTRAIL_STEPS_FIELD_KEY"), help="Custom steps field key (e.g., custom_steps_separated)")
    parser.add_argument("--expected-field", default=os.getenv("TESTRAIL_EXPECTED_FIELD_KEY"), help="Custom expected field key")
    parser.add_argument("--scenario-field", default=os.getenv("TESTRAIL_SCENARIO_FIELD_KEY"), help="Custom scenario type field key")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without calling TestRail")
    args = parser.parse_args()

    load_dotenv()

    cases = load_cases(args.file)
    client: TestRailClient = from_env()
    section_id = client.ensure_section(args.section_name)

    created_count = 0
    for case in cases:
        title = str(case.get("title") or "(Untitled Case)")
        fields = TestRailClient.map_test_case_to_fields(
            case,
            steps_field_key=args.steps_field,
            expected_field_key=args.expected_field,
            scenario_field_key=args.scenario_field,
        )
        if args.dry_run:
            print(f"[DRY-RUN] Would add case to section {section_id}: {title}\nFields: {json.dumps(fields, indent=2)}\n")
        else:
            _ = client.add_case(section_id=section_id, title=title, fields=fields)
            created_count += 1
            print(f"Created case: {title}")

    if not args.dry_run:
        print(f"Done. Created {created_count} cases in section {section_id}.")


if __name__ == "__main__":
    main()


