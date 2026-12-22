import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def merge_records(ranked_rows, research_records):
    # lookup table: domain -> research record
    research_by_domain = {record["domain"]: record for record in research_records}

    merged = []
    for row in ranked_rows:
        research = research_by_domain.get(row["domain"], {})  # {} if not found
        merged.append({**research, **row})  # ** unpacks both dicts into one new dict
    return merged


def load_merged(ranked_path=DATA_DIR / "ranked_accounts.csv", research_path=DATA_DIR / "research.json"):
    with open(ranked_path, encoding="utf-8-sig", newline="") as f:
        ranked_rows = list(csv.DictReader(f))
    with open(research_path, encoding="utf-8") as f:
        research_records = json.load(f)
    return merge_records(ranked_rows, research_records)


if __name__ == "__main__":  # runs only if you start this file directly
    companies = load_merged()
    print(len(companies))
    for c in companies:
        print(c["company_name"], c["score"], c["tier"],
              c.get("employee_count"), c.get("country"), c.get("parent_company"))