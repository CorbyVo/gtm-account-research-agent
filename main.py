import sys
from io_utils import read_companies, load_results, save_results
from research import research_company
import json                                        
from pathlib import Path


MAX_NEW_PER_RUN = 20
NEW_FILE = Path("new_accounts.json")

def main():
    companies = read_companies("companies.csv")
    results = load_results("research.json")
    done = {r["domain"] for r in results}
    failed = []
    attempts = 0
    new_accounts = []                              
    NEW_FILE.write_text(json.dumps(new_accounts), encoding="utf-8")

    for company in companies:
        name, domain = company["company_name"], company["domain"]
        if domain in done:
            print("Skipping (already saved):", name)
            continue

        if attempts >= MAX_NEW_PER_RUN:           
            print(f"Limit of {MAX_NEW_PER_RUN} reached, rest waits for the next run")
            break                                 
        attempts += 1 

        try:
            results.append(research_company(name, domain))
            save_results("research.json", results)
            done.add(domain)
            new_accounts.append(name)              
            NEW_FILE.write_text(json.dumps(new_accounts), encoding="utf-8") 
            print("Saved:", name)
        except Exception as e:
            print("Failed:", name, "-", e)
            failed.append(name)

    if failed:                                            
        print("Failed companies:", ", ".join(failed))     
        sys.exit(1)  


if __name__ == "__main__":
    main()