import streamlit as st
from openai import OpenAI

MODEL = "gpt-5.6-luna"

# Context so the model writes correct SQL for our GA4 data.
SCHEMA_CONTEXT = """
You write BigQuery Standard SQL for a GA4 export.

Always query this exact wildcard table:
  `orgpulse-498123.analytics_546150819.events_*`

Rules:
- Each row is one event; the event name is the column `event_name`.
- Events available: page_view, session_start, first_visit,
  user_engagement, scroll, form_start, form_submit.
- "sign-up" = the event form_submit. Conversion rate = form_submit / form_start.
- A "session" = the event session_start.
- Page URL and other details are in the nested array `event_params`.
  To read a value, UNNEST it, e.g. the page path:
    (SELECT value.string_value FROM UNNEST(event_params)
     WHERE key = 'page_location') AS page_location
- Traffic channel is in the record column `traffic_source`
  (traffic_source.source, traffic_source.medium).
- To filter by date use _TABLE_SUFFIX (format YYYYMMDD), e.g.
    WHERE _TABLE_SUFFIX BETWEEN '20260722' AND '20261215'
- Data covers 22 Jul 2026 to 15 Dec 2026. The dataset is small, so prefer
  simple counts over time-series trends unless clearly asked.

Return ONLY a single SQL SELECT statement — no explanation, no markdown,
no semicolon. Only SELECT queries are allowed.
"""


@st.cache_resource
def get_openai():
    return OpenAI(api_key=st.secrets["OPENAI_API_KEY"])


def question_to_sql(question: str) -> str:
    """Turn a plain-English question into BigQuery SQL."""
    client = get_openai()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SCHEMA_CONTEXT},
            {"role": "user", "content": question},
        ],
    )
    sql = resp.choices[0].message.content.strip()
    return sql.replace("```sql", "").replace("```", "").strip()


def answer_from_result(question: str, df) -> str:
    """Phrase the query result as a plain-English answer."""
    client = get_openai()
    preview = df.head(20).to_string(index=False)
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content":
                "Explain the data result in one or two clear sentences for a "
                "non-technical reader. Use the actual numbers from the table."},
            {"role": "user", "content":
                f"Question: {question}\n\nResult table:\n{preview}"},
        ],
    )
    return resp.choices[0].message.content.strip()