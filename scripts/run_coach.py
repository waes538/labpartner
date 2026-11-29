#!/usr/bin/env python3
"""Start and poll a Lab Study Coach session using its HTTP API."""
import os
import sys
import time

import requests


def main():
    base_url = os.environ["CREWAI_URL"].rstrip("/")
    token = os.environ["CREWAI_TOKEN"]
    lab_instructions = os.environ["LAB_INSTRUCTIONS"]
    canvas_access_token = os.environ["CANVAS_ACCESS_TOKEN"]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response = requests.post(
        base_url + "/kickoff",
        headers=headers,
        json={"inputs": {"lab_instructions": lab_instructions, "canvas_access_token": canvas_access_token}},
        timeout=60,
    )
    response.raise_for_status()
    kickoff = response.json()
    kickoff_id = kickoff.get("kickoff_id") or kickoff.get("id")
    if not kickoff_id:
        raise RuntimeError(f"Kickoff response did not include kickoff_id: {kickoff}")

    while True:
        time.sleep(15)
        status_response = requests.get(
            f"{base_url}/status/{kickoff_id}", headers=headers, timeout=60
        )
        status_response.raise_for_status()
        result = status_response.json()
        state = str(result.get("state", "")).upper()
        print(result, flush=True)
        if state in {"SUCCESS", "FAILED"}:
            return 1 if state == "FAILED" else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, requests.RequestException, RuntimeError) as error:
        print(f"Study coach request failed: {error}", file=sys.stderr)
        sys.exit(1)
