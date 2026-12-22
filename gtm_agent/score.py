import csv
import json
from gtm_agent.scoring import score_company
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def main():
    with open(DATA_DIR / "research.json", encoding="utf-8") as file:
        records = json.load(file)

    results = [score_company(r) for r in records]
    results.sort(key=lambda row: (row["score"], row["employee_count"] or 0), reverse=True)

    with open(DATA_DIR / "ranked_accounts.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    for row in results:
        print(row["score"], row["tier"], row["company_name"])


if __name__ == "__main__":
    main()