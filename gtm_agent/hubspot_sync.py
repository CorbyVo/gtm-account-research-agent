import os
import requests
from dotenv import load_dotenv
import sys
from gtm_agent.merge import load_merged
import traceback

load_dotenv()
token = os.getenv("HUBSPOT_TOKEN")
if not token:
    raise SystemExit("HUBSPOT_TOKEN is missing in .env")

BASE_URL = "https://api.hubapi.com/crm/v3/objects/companies"
HEADERS = {"Authorization": f"Bearer {token}"}


def find_company_id(domain):
    body = {
        "filterGroups": [{
            "filters": [{"propertyName": "domain", "operator": "EQ", "value": domain}]
        }],
        "limit": 1,
    }
    response = requests.post(f"{BASE_URL}/search", headers=HEADERS, json=body, timeout=10)
    response.raise_for_status()  # turns 4xx/5xx into an exception
    results = response.json()["results"]  # a list, empty if nothing matched
    return results[0]["id"] if results else None  # one-line if/else


def build_properties(company):
    properties = {
        "name": company["company_name"],
        "domain": company["domain"],
        "country": company.get("country"),
        "numberofemployees": company.get("employee_count"),
        "gtm_score": company["score"],
        "gtm_tier": company["tier"],
        "gtm_reason": company["reason"],
        "gtm_next_step": company["next_step"],
        "gtm_parent_company": company.get("parent_company"),
    }
    # dict comprehension: keep only the pairs that have a value
    return {key: value for key, value in properties.items() if value is not None}


def sync_company(company):
    body = {"properties": build_properties(company)}
    company_id = find_company_id(company["domain"])

    if company_id:
        response = requests.patch(f"{BASE_URL}/{company_id}", headers=HEADERS, json=body, timeout=10)
        action = "Updated"
    else:
        response = requests.post(BASE_URL, headers=HEADERS, json=body, timeout=10)
        action = "Created"

    response.raise_for_status()
    print(f"{action}: {company['company_name']}")


if __name__ == "__main__":
    failed = []
    for company in load_merged():
        try:
            sync_company(company)
        except requests.RequestException as error:  # HubSpot or network problem
            detail = error.response.text if error.response is not None else error
            print(f"Failed: {company['company_name']}: {detail}")
            failed.append(company["company_name"])
        except Exception:  # new: anything else, e.g. a missing field
            print(f"Failed: {company.get('company_name')}")
            traceback.print_exc(file=sys.stdout)
            failed.append(str(company.get("company_name")))

    if failed:
        print("Failed companies:", ", ".join(failed))
        sys.exit(1)