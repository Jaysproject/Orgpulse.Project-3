# OrgPulse GA4 Assistant

A plain-English analytics chatbot for OrgPulse's website data. Ask a question like "how many sign-ups did we get, and from which channel?" and it writes the BigQuery SQL, runs it against the Google Analytics 4 data, and answers in a sentence - no SQL knowledge needed.

**Live app:** https://orgpulseproject-3-mmrbmeys5kvwqxh8xpeb9e.streamlit.app/

**Built with:** Streamlit, Google BigQuery, and an LLM (OpenAI).

## What it does

Non-technical staff can ask questions about the website in plain English and get an answer back, along with the data and the exact query that produced it. It covers three areas: traffic, channels, and sign-ups.

## How it works

1. The user types a question.
2. `llm.py` sends the question to the LLM with a description of the GA4 dataset, and the model returns a single BigQuery SELECT query.
3. A safety rail allows read-only queries only (SELECT / WITH, no write keywords), backed by a view-only service account and a query cost cap.
4. `bq.py` runs the query against BigQuery.
5. The LLM turns the result into a plain-English answer. The app shows the answer, the data table, and the SQL it ran.

## Project structure

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit chat interface and example-question buttons |
| `llm.py` | Question to SQL, and query result to a plain-English answer |
| `bq.py` | BigQuery connection and query runner |
| `requirements.txt` | Python dependencies |

## Run it locally

1. Clone the repo, create a virtual environment, and run `pip install -r requirements.txt`.
2. Create a `.streamlit/secrets.toml` file with your OpenAI key and a BigQuery service-account block (this file is git-ignored and never committed):

```toml
OPENAI_API_KEY = "your-key"

[gcp_service_account]
# your service-account JSON fields
```

3. Run `streamlit run app.py`.

## About the data

- Source: Google Analytics 4 export in BigQuery (daily `events_*` tables).
- "Sign-up" is defined as the `form_submit` event (GA4 has no native sign_up event).

## Key finding

Most sign-ups happen on the /auth page (12 of 16), while the homepage - the single biggest entry point - produces none. Recommendation: add a sign-up call-to-action to the homepage.

## Limitations

- Small dataset (16 sign-ups total), so results are counts and simple percentages, not trends.
- About 70% of traffic is unattributed ("direct / none").
- The LLM generates the SQL, so the app always shows the query it ran for transparency.
