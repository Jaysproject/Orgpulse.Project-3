import re
import streamlit as st
from bq import run_query
from llm import question_to_sql, answer_from_result

st.title("OrgPulse GA4 Assistant")
st.write("Ask about the website data — traffic, channels, or sign-ups.")

# --- Point 4: example questions to guide non-technical users ---
EXAMPLES = [
    "How many sign-ups did we get?",
    "Which channel drives the most sign-ups?",
    "Which pages have the most sign-ups?",
]
st.caption("Try one:")
cols = st.columns(len(EXAMPLES))
for col, ex in zip(cols, EXAMPLES):
    if col.button(ex):
        st.session_state.question = ex

question = st.text_input(
    "Your question:",
    key="question",
    placeholder="e.g. How many sign-ups did we get, and from which channel?",
)

# --- Point 1: safety rail — allow SELECT and WITH, block anything that writes ---
FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|create|merge|alter|truncate|grant)\b",
    re.IGNORECASE,
)

def is_read_only(sql: str) -> bool:
    s = sql.strip().lower()
    return (s.startswith("select") or s.startswith("with")) and not FORBIDDEN.search(sql)

if question:
    with st.spinner("Thinking…"):
        sql = question_to_sql(question)

    if not is_read_only(sql):
        st.error("I can only run read-only queries. Try rephrasing your question.")
    else:
        try:
            df = run_query(sql)
            if df.empty:
                # --- Point 3: handle an empty result ---
                st.info("I ran the query, but there's no data matching that question.")
            else:
                st.subheader("Answer")
                st.write(answer_from_result(question, df))
                st.subheader("Data")
                st.dataframe(df)
            with st.expander("See the SQL it ran"):
                st.code(sql, language="sql")
        except Exception as e:
            st.error(f"Something went wrong running that query: {e}")