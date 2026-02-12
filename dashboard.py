import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

# Connect DB
DB_URL = "oracle+oracledb://s6610210716:s6610210716@172.25.2.22:1521/?service_name=XEPDB1"
engine = create_engine(DB_URL)

st.title("🛡️ AI SQL Injection Monitoring")

# Auto Refresh ทุก 10 วินาที
if st.button('Refresh Data'):
    st.rerun()

# ดึงข้อมูล
query = "SELECT * FROM sqli_log ORDER BY created_at DESC FETCH FIRST 50 ROWS ONLY"
df = pd.read_sql(query, engine)

# แสดง Metric
total_attacks = len(pd.read_sql("SELECT log_id FROM sqli_log WHERE result='SQL Injection'", engine))
st.metric(label="Total Attacks Detected", value=total_attacks, delta="Live Count")

# แสดงตารางสีแดงถ้าเป็น SQLi
st.subheader("Latest Logs")
def highlight_risk(val):
    color = 'red' if val == 'SQL Injection' else 'green'
    return f'color: {color}'

st.dataframe(df.style.map(highlight_risk, subset=['result']))