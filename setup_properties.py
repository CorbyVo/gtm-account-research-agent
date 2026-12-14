import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("HUBSPOT_ACCESS_TOKEN")
if not token:
    raise SystemExit("HUBSPOT_TOKEN is missing in .env")

URL = "https://api.hubapi.com/crm/v3/properties/companies"
HEADERS = {"Authorization": f"Bearer {token}"}

# (internal name, label, data type, input field)
PROPERTIES = [
    ("gtm_score", "GTM Score", "number", "number"),
    ("gtm_tier", "GTM Tier", "string", "text"),
    ("gtm_reason", "GTM Reason", "string", "textarea"),
    ("gtm_next_step", "GTM Next Step", "string", "textarea"),
    ("gtm_parent_company", "GTM Parent Company", "string", "text"),
]

for name, label, data_type, field_type in PROPERTIES:  # unpacks each tuple into 4 variables
    body = {
        "name": name,
        "label": label,
        "type": data_type,
        "fieldType": field_type,
        "groupName": "companyinformation",
    }
    response = requests.post(URL, headers=HEADERS, json=body, timeout=10)

    if response.status_code == 201:
        print(f"Created: {name}")
    elif response.status_code == 409:
        print(f"Already exists: {name}")
    else:
        print(f"Failed: {name} ({response.status_code}) {response.text}")