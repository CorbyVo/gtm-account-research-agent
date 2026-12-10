from io_utils import read_companies, load_results, save_results
from research import research_company


def main():
    companies = read_companies("companies.csv")
    results = load_results("research.json")
    done = {r["domain"] for r in results}

    for company in companies:
        name, domain = company["company_name"], company["domain"]
        if domain in done:
            print("Skipping (already saved):", name)
            continue

        try:
            results.append(research_company(name, domain))
            save_results("research.json", results)
            print("Saved:", name)
        except Exception as e:
            print("Failed:", name, "-", e)


if __name__ == "__main__":
    main()