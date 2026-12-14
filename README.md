# GTM Account Research & Prioritization Agent

An AI workflow that researches a list of companies, scores how good a
customer each would be for a cybersecurity awareness-training product,
and produces a ranked list for sales reps.

## Pipeline

companies.csv -> AI research agent -> scoring -> HubSpot sync -> daily digest

## Input

The input is `companies.csv` (columns: `company_name`, `domain`).
In a real setup, this list could later come from HubSpot or a lead
export instead of a CSV.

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

## Data

Only public or synthetic data is used. No real customer data.

## Status

Work in progress, built version by version (V0 to V6).
V0 (setup) and V1 (research) are done. Current version: V2 (scoring).
