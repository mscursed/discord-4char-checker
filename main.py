#!/usr/bin/env python3
"""Discord 4-character username availability checker.

Install:  pip install -r requirements.txt
Run:      python main.py --charset letters --limit 200

No account token is needed or used.
"""
from __future__ import annotations

import argparse
import itertools
import random
import string
import time
from pathlib import Path

import requests

URL = "https://discord.com/api/v9/unique-username/username-attempt-unauthed"
CHARSETS = {
    "letters": string.ascii_lowercase,
    "alnum": string.ascii_lowercase + string.digits,
    "all": string.ascii_lowercase + string.digits + "_.",
}
CHECKED = Path("checked.txt")
FREE = Path("free.txt")


def candidates(charset: str, done: set[str]) -> list[str]:
    names = (
        name
        for name in map("".join, itertools.product(CHARSETS[charset], repeat=4))
        if ".." not in name and name not in done
    )
    result = list(names)
    random.shuffle(result)
    return result


def check(session: requests.Session, name: str) -> bool | None:
    """True - available, False - taken, None - unclear response."""
    while True:
        response = session.post(URL, json={"username": name}, timeout=15)

        if response.status_code == 429:
            try:
                wait = float(response.json()["retry_after"])
            except (ValueError, KeyError):
                wait = float(response.headers.get("Retry-After", 60))
            print(f"Rate limited by Discord, waiting {wait:.0f} s")
            time.sleep(wait + 1)
            continue

        if response.status_code == 200:
            taken = response.json().get("taken")
            if isinstance(taken, bool):
                return not taken

        print(f"{name}: HTTP {response.status_code} {response.text[:200]}")
        if response.status_code in (401, 403):
            raise SystemExit("Discord is rejecting requests, stopping.")
        return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--charset", choices=CHARSETS, default="alnum")
    parser.add_argument("--limit", type=int, default=500)
    parser.add_argument("--delay", type=float, default=3.0)
    args = parser.parse_args()

    done = set(CHECKED.read_text().split()) if CHECKED.exists() else set()
    queue = candidates(args.charset, done)[: args.limit]
    session = requests.Session()

    with CHECKED.open("a") as checked, FREE.open("a") as free:
        for number, name in enumerate(queue, 1):
            try:
                available = check(session, name)
            except requests.RequestException as error:
                print(f"{name}: network error: {error}")
                time.sleep(10)
                continue

            if available is not None:
                print(f"[{number}/{len(queue)}] {name}: "
                      f"{'AVAILABLE' if available else 'taken'}")
                print(name, file=checked, flush=True)
                if available:
                    print(name, file=free, flush=True)

            time.sleep(max(args.delay, 1.0) + random.random())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped. Progress saved.")
