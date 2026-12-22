import sys
from gtm_agent.io_utils import read_companies, load_results, save_results
from gtm_agent.research import research_company
import json                                        
import traceback
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


MAX_NEW_PER_RUN = 20

NEW_FILE = DATA_DIR / "new_accounts.json"
COMPANIES_FILE = DATA_DIR / "companies.csv"
RESEARCH_FILE = DATA_DIR / "research.json"

def main():

    new_accounts = []                              
    NEW_FILE.write_text(json.dumps(new_accounts), encoding="utf-8")

    companies = read_companies(COMPANIES_FILE)
    results = load_results(RESEARCH_FILE)
    done = {r["domain"] for r in results}
    failed = []
    attempts = 0
    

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
            save_results(RESEARCH_FILE, results)
            done.add(domain)
            new_accounts.append(name)              
            NEW_FILE.write_text(json.dumps(new_accounts), encoding="utf-8") 
            print("Saved:", name)
        except Exception:
            print("Failed:", name, domain)
            traceback.print_exc(file=sys.stdout)
            failed.append(name)

    if failed:                                            
        print("Failed companies:", ", ".join(failed))     
        sys.exit(1)  


if __name__ == "__main__":
    main()