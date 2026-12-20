import streamlit as st
from bq import run_query
from llm import question_to_sql, answer_from_result

st.title("OrgPulse GA4 Assistant")
st.write("Ask about the website data — traffic, channels, or sign-ups.")

question = st.text_input(
    "Your question:",
    placeholder="e.g. How many sign-ups did we get, and from which channel?",
)

if question:
    with st.spinner("Thinking…"):
        sql = question_to_sql(question)

    # Safety rail: only allow read-only SELECT queries
    if not sql.strip().lower().startswith("select"):
        st.error("I can only run read-only queries. Try rephrasing your question.")
    else:
        try:
            df = run_query(sql)
            st.subheader("Answer")
            st.write(answer_from_result(question, df))
            st.subheader("Data")
            st.dataframe(df)
            with st.expander("See the SQL it ran"):
                st.code(sql, language="sql")
        except Exception as e:
            st.error(f"Something went wrong running that query: {e}")