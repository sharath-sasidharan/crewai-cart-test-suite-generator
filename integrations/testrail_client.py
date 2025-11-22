import base64
import datetime
import json
import os
from typing import Any, Dict, List, Optional

import requests


class TestRailClient:
    def __init__(
        self,
        base_url: str,
        username: str,
        api_key: str,
        project_id: int,
        suite_id: Optional[int] = None,
        section_id: Optional[int] = None,
        timeout_seconds: int = 30,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.api_key = api_key
        self.project_id = project_id
        self.suite_id = suite_id
        self.section_id = section_id
        self.timeout_seconds = timeout_seconds

        self._session = requests.Session()
        auth_token = base64.b64encode(f"{username}:{api_key}".encode("utf-8")).decode("ascii")
        self._session.headers.update(
            {
                "Authorization": f"Basic {auth_token}",
                "Content-Type": "application/json",
            }
        )

    # --- REST helpers ---
    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = f"{self.base_url}/index.php?/api/v2/{path}"
        resp = self._session.get(url, params=params, timeout=self.timeout_seconds)
        self._raise_for_status(resp)
        return resp.json()

    def _post(self, path: str, data: Dict[str, Any]) -> Any:
        url = f"{self.base_url}/index.php?/api/v2/{path}"
        resp = self._session.post(url, data=json.dumps(data), timeout=self.timeout_seconds)
        self._raise_for_status(resp)
        return resp.json()

    @staticmethod
    def _raise_for_status(resp: requests.Response) -> None:
        try:
            resp.raise_for_status()
        except requests.HTTPError as e:
            details: str
            try:
                details = json.dumps(resp.json())
            except Exception:
                details = resp.text
            raise RuntimeError(f"TestRail API error {resp.status_code}: {details}") from e

    # --- API methods (v2) ---
    def get_sections(self, suite_id: Optional[int] = None) -> List[Dict[str, Any]]:
        sid = suite_id if suite_id is not None else self.suite_id
        # If suite_id is provided (multi-suite projects), include it
        if sid is not None:
            resp = self._get(f"get_sections/{self.project_id}&suite_id={sid}")
        else:
            # Else, single-suite projects don't require suite_id
            resp = self._get(f"get_sections/{self.project_id}")
        # Normalize API response shape
        if isinstance(resp, dict) and "sections" in resp and isinstance(resp["sections"], list):
            return resp["sections"]
        if isinstance(resp, list):
            return resp
        return []

    def add_section(self, name: str, suite_id: Optional[int] = None, parent_id: Optional[int] = None) -> Dict[str, Any]:
        sid = suite_id if suite_id is not None else self.suite_id
        payload: Dict[str, Any] = {"name": name}
        # Include suite_id only for multi-suite projects
        if sid is not None:
            payload["suite_id"] = sid
        if parent_id is not None:
            payload["parent_id"] = parent_id
        return self._post(f"add_section/{self.project_id}", payload)

    def add_case(self, section_id: int, title: str, fields: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload: Dict[str, Any] = {"title": title}
        if fields:
            payload.update(fields)
        return self._post(f"add_case/{section_id}", payload)

    # --- High-level helpers ---
    def ensure_section(self, name: Optional[str]) -> int:
        if self.section_id is not None:
            return self.section_id
        if name is None:
            name = f"AI Generated {datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}"
        sections = self.get_sections()
        for s in sections:
            if s.get("name") == name:
                self.section_id = int(s["id"])  # type: ignore[arg-type]
                return self.section_id
        created = self.add_section(name)
        self.section_id = int(created["id"])  # type: ignore[arg-type]
        return self.section_id

    @staticmethod
    def map_test_case_to_fields(
        case: Dict[str, Any],
        steps_field_key: Optional[str] = None,
        expected_field_key: Optional[str] = None,
        scenario_field_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Map our JSON structure to TestRail case fields.

        Defaults to minimal fields if custom fields are not configured.
        You can pass custom field keys via env to match your TestRail instance
        (e.g., CUSTOM_STEPS_FIELD_KEY=custom_steps_separated).
        """
        fields: Dict[str, Any] = {}

        # Optional: scenario type (positive/negative/boundary)
        scenario = case.get("scenario_type")
        if scenario and scenario_field_key:
            fields[scenario_field_key] = str(scenario)

        # Optional: steps
        steps = case.get("steps")
        expected = case.get("expected_result")
        if steps_field_key and isinstance(steps, list):
            # If using steps_separated format
            if steps_field_key.endswith("_separated"):
                steps_payload = []
                for s in steps:
                    steps_payload.append({"content": str(s), "expected": str(expected) if expected else ""})
                fields[steps_field_key] = steps_payload
            else:
                # Fallback: single string field
                fields[steps_field_key] = "\n".join(str(s) for s in steps)
        else:
            # No steps field configured; try to include details in a generic description
            description_lines = []
            data_dict = case.get("data")
            if isinstance(steps, list) and steps:
                description_lines.append("Steps:\n- " + "\n- ".join(str(s) for s in steps))
            if data_dict:
                try:
                    description_lines.append("Data:\n" + json.dumps(data_dict, indent=2))
                except Exception:
                    description_lines.append(f"Data: {data_dict}")
            if expected:
                description_lines.append(f"Expected: {expected}")
            if description_lines:
                fields["custom_description"] = "\n\n".join(description_lines)

        # Expected result field, if configured
        if expected and expected_field_key:
            fields[expected_field_key] = str(expected)

        return fields


def from_env() -> TestRailClient:
    base_url = os.getenv("TESTRAIL_BASE_URL", "").strip()
    username = os.getenv("TESTRAIL_USERNAME", "").strip()
    api_key = os.getenv("TESTRAIL_API_KEY", os.getenv("TESTRAIL_PASSWORD", "").strip())
    project_id = os.getenv("TESTRAIL_PROJECT_ID", "").strip()
    suite_id = os.getenv("TESTRAIL_SUITE_ID", "").strip() or None
    section_id = os.getenv("TESTRAIL_SECTION_ID", "").strip() or None

    if not base_url or not username or not api_key or not project_id:
        raise SystemExit(
            "Missing TestRail configuration. Set TESTRAIL_BASE_URL, TESTRAIL_USERNAME, TESTRAIL_API_KEY (or TESTRAIL_PASSWORD), TESTRAIL_PROJECT_ID."
        )

    return TestRailClient(
        base_url=base_url,
        username=username,
        api_key=api_key,
        project_id=int(project_id),
        suite_id=int(suite_id) if suite_id else None,
        section_id=int(section_id) if section_id else None,
    )


