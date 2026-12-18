# GTM Account Research & Prioritization Agent

An AI workflow that researches a list of companies, scores how good a
customer each would be for a cybersecurity awareness-training product,
and produces a ranked list for sales reps. It runs on a schedule, so the
list is ready every weekday morning.

## Pipeline

n8n schedule (weekdays 08:00) -> `run_all.py`:

companies.csv -> AI research agent -> scoring -> daily digest (Slack) -> HubSpot sync

| Step | Script | Result |
|---|---|---|
| Research | `main.py` | `research.json` |
| Scoring | `score.py` | `ranked_accounts.csv` |
| Digest | `digest.py` | top 10 in `digest.md` and Slack |
| CRM sync | `hubspot_sync.py` | companies created or updated in HubSpot |

## Project structure

    gtm-account-research-agent/
    |-- run_all.py            # entry point: runs the four steps, writes run.log
    |-- main.py               # step 1: researches new companies -> research.json
    |-- research.py           # Claude call with web search and structured output
    |-- io_utils.py           # read/write helpers for the CSV and JSON files
    |-- score.py              # step 2: scores and ranks -> ranked_accounts.csv
    |-- scoring.py            # scoring rules (no file access, no API calls)
    |-- digest.py             # step 3: top 10 digest -> digest.md and Slack
    |-- merge.py              # joins ranked_accounts.csv with research.json
    |-- hubspot_sync.py       # step 4: creates or updates companies in HubSpot
    |-- setup_properties.py   # one-time: creates the custom HubSpot properties
    |-- check_hubspot.py      # one-time: tests the HubSpot connection
    |-- notify_failure.py     # Slack alert, used by the n8n error path
    |-- companies.csv         # input: company_name, domain
    |-- requirements.txt      # Python packages
    |-- research.json         # output of step 1
    |-- ranked_accounts.csv   # output of step 2
    |-- digest.md             # output of step 3
    |-- run.log               # log of the last runs (not in Git)
    |-- new_accounts.json     # companies researched in the last run (not in Git)
    `-- .env                  # API keys (not in Git)

## How to run

1. Install the requirements:

        pip install -r requirements.txt

2. Create a `.env` file in the project folder with your keys:

        ANTHROPIC_API_KEY=...
        SLACK_WEBHOOK_URL=...
        HUBSPOT_TOKEN=...

3. Create the custom HubSpot properties (once):

        python setup_properties.py

4. Run the whole pipeline:

        python run_all.py

`run_all.py` runs all four steps and writes the output to `run.log`. If a
step fails, the run ends with an error. If scoring fails, the digest and
HubSpot sync are skipped, so no outdated scores are sent.

Each step can also be run alone, for example `python score.py`.

## Automation (n8n)

A local n8n workflow, "GTM daily run", starts `run_all.py` without a manual
step:

    Schedule Trigger (cron 0 8 * * 1-5, Europe/Berlin)
      -> Execute Command: run_all.py
           on error -> Execute Command: notify_failure.py (Slack alert)

- The schedule runs on weekdays at 08:00 (Europe/Berlin).
- If a run fails, `notify_failure.py` posts a short message to Slack, and
  the details are in `run.log`.
- Secrets stay in `.env`. n8n only runs the commands and holds no keys.
- The Execute Command node is disabled by default in n8n 2.x. Start n8n
  with it enabled (PowerShell):

        $env:NODES_EXCLUDE="[]"
        n8n start

## Input

The input is `companies.csv` (columns: `company_name`, `domain`).
In a real setup, this list could later come from HubSpot or a lead
export instead of a CSV.

## Cost control

- Only new domains are researched. Saved companies are skipped.
- At most 20 research attempts per run (`MAX_NEW_PER_RUN` in `main.py`).
  The rest waits for the next run.
- A failed research attempt is not saved, so the next run tries it again.
- The digest shows how many new accounts were researched in the run.

## Scoring rules

Score = Size + Industry + Region (max 100). Rule-based with no API calls,
so it is free, reproducible and explainable.

| Signal | Rule | Max |
|---|---|---|
| Size (employees) | <50: 0, 50-249: 15, 250-999: 25, 1000-4999: 35, 5000+: 40, unknown: 0 (noted in reason) | 40 |
| Industry | high pressure: 35, medium pressure: 20, all others: 0 (see below) | 35 |
| Region | EU incl. Germany: 25, Switzerland: 10, elsewhere: 0 | 25 |

- **High pressure:** banking, insurance, financial_services, healthcare,
  pharmaceuticals, energy, water_and_waste, telecommunications,
  transport_and_logistics, public_sector
- **Medium pressure:** technology, medical_technology, manufacturing,
  automotive, chemicals, food_and_agriculture

Priority tier: **A** >= 75, **B** 50-74, **C** < 50.

Industry groups are inspired by NIS2 and partly a sales judgement.
Region is a simplified proxy for regulatory pressure (e.g. NIS2, or DORA
for financial firms). The score does not check whether a law applies to a
company.

Test the scoring rules with `python scoring.py`.

## Limitations

- The schedule uses a local n8n, so the PC must be on and n8n must be
  running at 08:00. Otherwise that day's run is skipped, with no alert.
  Upgrade path: hosted n8n or GitHub Actions.
- A company whose research always fails is retried on every run and uses
  one of the 20 slots each time.
- Companies removed from `companies.csv` are not deleted in HubSpot.
- Several companies can reach the same score, so their order is arbitrary.

## Data

Only public or synthetic data is used. No real customer data.

## Status

Built version by version (V0 to V6).
V0 to V5 are done (setup, research, scoring, digest, HubSpot sync,
automation). Current version: V6 (polish).
