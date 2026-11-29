#!/usr/bin/env python3
"""Start and poll a Lab Study Coach CrewAI session."""
import os
import sys
import time

import requests


def required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Required environment variable {name} is not set")
    return value


def main():
    base_url = required("CREWAI_URL").rstrip("/")
    token = required("CREWAI_TOKEN")
    instructions = required("LAB_INSTRUCTIONS")
    canvas_token = required("CANVAS_ACCESS_TOKEN")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response = requests.post(
        f"{base_url}/kickoff",
        headers=headers,
        json={"inputs": {"lab_instructions": instructions, "canvas_access_token": canvas_token}},
        timeout=60,
    )
    response.raise_for_status()
    kickoff = response.json()
    kickoff_id = kickoff.get("kickoff_id") or kickoff.get("id")
    if not kickoff_id:
        raise RuntimeError(f"Kickoff response did not contain kickoff_id or id: {kickoff}")
    print(f"Started study session: {kickoff_id}", flush=True)

    while True:
        time.sleep(15)
        status_response = requests.get(
            f"{base_url}/status/{kickoff_id}", headers=headers, timeout=60
        )
        status_response.raise_for_status()
        result = status_response.json()
        state = str(result.get("state", "")).upper()
        print(f"Session state: {state or 'UNKNOWN'}", flush=True)
        if state in {"SUCCESS", "FAILED"}:
            print(result)
            if state == "FAILED":
                sys.exit(1)
            return


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, RuntimeError, ValueError) as exc:
        print(f"Study session error: {exc}", file=sys.stderr)
        sys.exit(1)
