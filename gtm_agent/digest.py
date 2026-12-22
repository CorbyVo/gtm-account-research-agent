import csv
from datetime import date
import os
import requests
from dotenv import load_dotenv
import sys
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"


load_dotenv()

RANKED_FILE = "ranked_accounts.csv"
TOP_N = 10


def read_top_accounts(path=DATA_DIR / RANKED_FILE, n=TOP_N):
    with open(path, newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    return rows[:n]


def build_digest(rows):
    today = date.today().strftime("%d.%m.%Y")
    lines = [f"# Daily Account Digest ({today})", ""]
    lines.append("Start your day with these accounts:")
    lines.append("")

    for i, row in enumerate(rows, start=1):
        lines.append(f"**{i}. {row['company_name']}** (Tier {row['tier']}, {row['score']} pts)")
        lines.append(f"- Why: {row['reason']}")
        lines.append(f"- Next step: {row['next_step']}")
        lines.append("")

    return "\n".join(lines)


def build_new_section(path=DATA_DIR / "new_accounts.json"):
    names = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as file:
            names = json.load(file)

    if not names:
        return "\nNo new accounts in this run."

    lines = ["", f"**New in this run: {len(names)}**"]
    lines += [f"- {name}" for name in names]
    return "\n".join(lines)


OUTPUT_FILE = DOCS_DIR / "digest.md"

def save_digest(message, path=OUTPUT_FILE):
    with open(path, "w", encoding="utf-8") as file:
        file.write(message)


def to_slack_format(message):
    # Slack uses *bold* (single asterisk) and has no # headings
    lines = message.replace("**", "*").split("\n")
    lines[0] = "*" + lines[0].lstrip("# ") + "*"
    return "\n".join(lines)


def send_to_slack(message):
    url = os.getenv("SLACK_WEBHOOK_URL")
    if not url:
        raise RuntimeError("SLACK_WEBHOOK_URL is missing in .env")
    try:
        response = requests.post(url, json={"text": to_slack_format(message)}, timeout=10)
    except requests.RequestException as error:
        # only the error type, never the URL
        raise RuntimeError(f"Slack request failed: {type(error).__name__}") from None
    if response.status_code != 200 or response.text != "ok":
        raise RuntimeError(f"Slack returned {response.status_code}: {response.text[:200]}")


if __name__ == "__main__":
    rows = read_top_accounts()
    message = build_digest(rows)
    message += "\n" + build_new_section()
    save_digest(message)
    print(f"Digest saved to {OUTPUT_FILE}")

    try:
        send_to_slack(message)
        print("Digest sent to Slack")
    except Exception as e:
        print(f"Slack send failed: {e}")
        sys.exit(1)