import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("HUBSPOT_ACCESS_TOKEN")
if not token:
    raise SystemExit("HUBSPOT_TOKEN is missing in .env")

response = requests.get(
    "https://api.hubapi.com/crm/v3/objects/companies",
    headers={"Authorization": f"Bearer {token}"},  # this is how HubSpot knows it's you
    params={"limit": 1},                           # fetch just one company
    timeout=10,
)
print(response.status_code)
print(response.json())