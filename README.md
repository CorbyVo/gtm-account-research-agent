# GTM Account Research & Prioritization Agent 

[▶ Watch the 2-minute demo](https://youtu.be/3GllO4wF6SI)

An AI workflow that researches a list of companies, scores how well each one fits a cybersecurity awareness training vendor, sends a ranked digest to Slack and syncs the results to HubSpot.

> Portfolio project that uses only public or synthetic data.

## The problem

Sales reps spend time researching accounts by hand and deciding whom to contact first. This project automates that: reps start the day with a ranked list, a reason for each account and a suggested next step.

**Estimated time saved:** about 15 minutes of manual research per new account, so roughly 2.5 hours for 10 accounts. This is an assumption, not a measurement.

## Tech stack

| Area | Tools |
|---|---|
| Language | Python |
| AI research | Claude API (Haiku) with web search and structured output |
| Automation | n8n (self-hosted), Node.js |
| CRM | HubSpot API |
| Notifications | Slack incoming webhook |
| Libraries | `anthropic`, `requests`, `python-dotenv` |
| Testing | pytest |

## Architecture

```mermaid
flowchart TD
    N["n8n schedule<br>weekdays 08:00"] --> R[run_all.py]
    C[(companies.csv)] --> M
    R --> M["1. Research new domains<br>Claude API + web search"]
    M --> J[(research.json)]
    J --> SC["2. Rule-based scoring"]
    SC --> RA[(ranked_accounts.csv)]
    RA --> D["3. Top 10 digest"]
    D --> S[Slack]
    RA --> H["4. CRM sync"]
    J --> H
    H --> HS[HubSpot]
    N -. on failure .-> F[Slack alert]
```

See a [sample digest](docs/sample_digest.md).

## Project structure

```text
gtm-account-research-agent/
│
├── gtm_agent/
│   ├── __init__.py             # Marks the folder as a package
│   ├── main.py                 # Step 1: research new companies
│   ├── research.py             # Claude call with web search
│   ├── io_utils.py             # CSV and JSON helpers
│   ├── scoring.py              # Scoring rules
│   ├── score.py                # Step 2: score and rank
│   ├── digest.py               # Step 3: digest to file and Slack
│   ├── merge.py                # Joins ranking and research data
│   ├── hubspot_sync.py         # Step 4: HubSpot sync
│   └── notify_failure.py       # Slack alert on failed runs
│
├── data/
│   ├── companies.csv           # Input list
│   ├── research.json           # Research results
│   └── ranked_accounts.csv     # Scored and ranked accounts
│
├── docs/
│   └── sample_digest.md        # Example Slack digest
│
├── scripts/
│   ├── check_key.py            # Tests the Claude API key
│   ├── check_hubspot.py        # Tests the HubSpot connection
│   ├── setup_properties.py     # Creates the HubSpot properties
│   └── start_n8n.bat           # Starts n8n
│
├── tests/
│   ├── test_pipeline.py        # Formatting and merge tests
│   └── test_scoring.py         # Scoring rule tests
│
├── run_all.py                  # Runs the whole pipeline
├── requirements.txt            # Python packages
└── .env.example                # Template for API keys
```

## Scoring logic

The AI only does the research. The score comes from fixed rules, so it is reproducible, explainable and costs no API calls.

**Score = Size + Industry + Region** (max 100)

| Signal | Rule | Max |
|---|---|---|
| Size (employees) | under 50: 0, 50–249: 15, 250–999: 25, 1000–4999: 35, 5000+: 40, unknown: 0 | 40 |
| Industry | high pressure: 35, medium pressure: 20, others: 0 | 35 |
| Region | EU incl. Germany: 25, Switzerland: 10, elsewhere: 0 | 25 |

- **High pressure:** banking, insurance, financial services, healthcare, pharmaceuticals, energy, water and waste, telecommunications, transport and logistics, public sector
- **Medium pressure:** technology, medical technology, manufacturing, automotive, chemicals, food and agriculture

**Priority tier:** A is 75 or more, B is 50–74, C is below 50.

Industry groups are inspired by NIS2 and partly a sales judgement. Region is a simple proxy for regulatory pressure. The score does not check whether a law applies to a company.

## How to run

Commands are for Windows PowerShell. You need Python, Git, an Anthropic API key, a Slack incoming webhook and a HubSpot account.

**1. Install**

```powershell
git clone https://github.com/CorbyVo/gtm-account-research-agent.git
cd gtm-account-research-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

**2. Configure**

Fill in `ANTHROPIC_API_KEY`, `SLACK_WEBHOOK_URL` and `HUBSPOT_TOKEN` in `.env`. The HubSpot Service Key needs the scopes `crm.objects.companies.read`, `crm.objects.companies.write` and `crm.schemas.companies.write`. Then create the custom properties once:

```powershell
python scripts\setup_properties.py
```

**3. Run**

Add companies to `data/companies.csv` (columns `company_name,domain`), then:

```powershell
python run_all.py          # whole pipeline, logs to run.log
python -m pytest -v        # tests
```

Single steps run as modules, for example `python -m gtm_agent.score`. Only new domains are researched, with at most 20 attempts per run to control API cost.

**4. Schedule (optional)**

Install [n8n](https://n8n.io) (`npm install -g n8n`) and start it with `scripts\start_n8n.bat`. Create a workflow (timezone `Europe/Berlin`):

1. Schedule Trigger with cron `0 8 * * 1-5`.
2. Execute Command, with On Error set to "Continue (using error output)":
   `cd /d "C:\path\to\project" && ".venv\Scripts\python.exe" run_all.py`
3. Execute Command on the error output:
   `cd /d "C:\path\to\project" && ".venv\Scripts\python.exe" -m gtm_agent.notify_failure`

## Limitations

- Each domain is researched only once to save API costs. Later changes, such as a new employee count or parent company, are not picked up, so scores and HubSpot fields can become outdated. To refresh a company, delete its record from data/research.json and run the pipeline again. A future version could re-research records after a set age, for example 90 days.
- The PC and local n8n must be running at 08:00, otherwise the run is skipped without an alert. A hosted scheduler would solve this.
- Research can be wrong or outdated. Each record includes sources and a confidence level.
- Accounts with equal scores have no meaningful order.
- A company whose research always fails is retried every run and uses one of the 20 attempts.
- HubSpot sync does not delete removed companies or sync subsidiaries.
- The input is a CSV. Later, it could come from HubSpot or a lead export.
