import streamlit as st
from google.cloud import bigquery
from google.oauth2 import service_account


@st.cache_resource
def get_client():
    """Sign in to BigQuery using the service account stored in secrets."""
    info = dict(st.secrets["gcp_service_account"])
    # Repair the private key's line breaks (handles pasted \n)
    info["private_key"] = info["private_key"].replace("\\n", "\n")
    creds = service_account.Credentials.from_service_account_info(info)
    return bigquery.Client(credentials=creds, project=creds.project_id)


def run_query(sql: str):
    """Run a SQL query and return the result as a table (DataFrame)."""
    client = get_client()
    return client.query(sql).to_dataframe()