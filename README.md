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

## Data

Only public or synthetic data is used. No real customer data.

## Status

Work in progress, built version by version (V0 to V6).
Current version: V0 (setup).