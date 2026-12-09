import csv
import os

from dotenv import load_dotenv

load_dotenv()

def load_companies(path="companies.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("ANTHROPIC_AIP_KEY missing. Check your .env file.")

    companies = load_companies()
    print("hello")
    print(f"Loaded {len(companies)} companies, first: {companies[0]['company_name']}")


if __name__ == "__main__":
    main()