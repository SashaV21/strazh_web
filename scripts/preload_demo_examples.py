#!/usr/bin/env python3
"""Preload demo examples through the Strazh API to warm Redis/RAG cache."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import httpx
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "demo_examples.yaml"
BASE_URL = "http://localhost:8000/api/strazh/v1"
DEMO_USER = {"username": "demo", "password": "demo12345"}


def login(client: httpx.Client) -> str:
    response = client.post(f"{BASE_URL}/auth/login", json=DEMO_USER)
    response.raise_for_status()
    return response.json()["access_token"]


def wait_submission(client: httpx.Client, token: str, submission_id: str) -> None:
    headers = {"Authorization": f"Bearer {token}"}
    for _ in range(60):
        response = client.get(f"{BASE_URL}/submissions/{submission_id}", headers=headers)
        response.raise_for_status()
        status = response.json()["analysis_status"]
        if status in ("done", "failed"):
            print(f"  status={status}")
            return
        time.sleep(2)
    print("  timeout waiting for analysis")


def main() -> int:
    if not CONFIG_PATH.exists():
        print(f"Config not found: {CONFIG_PATH}")
        return 1

    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    examples = data.get("examples", [])

    with httpx.Client(timeout=120.0) as client:
        token = login(client)
        headers = {"Authorization": f"Bearer {token}"}

        for example in examples:
            name = example.get("name", "unnamed")
            text = example.get("text", "").strip()
            if not text:
                continue
            print(f"Preloading: {name}")
            response = client.post(
                f"{BASE_URL}/submissions",
                headers=headers,
                data={"text": text},
            )
            response.raise_for_status()
            submission_id = response.json()["id"]
            wait_submission(client, token, submission_id)

    print("Demo examples preloaded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
