import pandas as pd
from sqlalchemy import create_engine, text
import joblib
from datetime import datetime
import time
import sys
import os

# =========================
# 1) CONFIG & SETUP
# =========================
print("🚀 Starting AI Watchdog Service...")

DB_URL = "oracle+oracledb://s6610210716:s6610210716@172.25.2.22:1521/?service_name=XEPDB1"

try:
    engine = create_engine(DB_URL)
    # Test connection
    with engine.connect() as conn:
        pass
    print("✅ Database Connected")
except Exception as e:
    print(f"❌ Database Connection Error: {e}")
    sys.exit(1)

try:
    model = joblib.load("sqli_model.pkl")
    vectorizer = joblib.load("vectorizer.pkl")
    print("✅ AI Model Loaded")
except FileNotFoundError:
    print("❌ Model files not found!")
    sys.exit(1)

print("\n👀 Watchdog is ACTIVE. Waiting for new logs from SQL Developer...")
print("Press Ctrl+C to stop.\n")

# =========================
# 2) INFINITE LOOP
# =========================
while True:
    try:
        # --- A. ดึงข้อมูลที่ยังไม่ได้ตรวจ (Result is NULL) ---
        query_logs = "SELECT log_id, query_text FROM sqli_log WHERE result IS NULL FETCH FIRST 50 ROWS ONLY"
        df = pd.read_sql(query_logs, engine)

        if df.empty:
            # ถ้าไม่มีงาน ให้หลับ 5 วินาที แล้ววนลูปใหม่
            print(".", end="", flush=True) # พิมพ์จุดเพื่อบอกว่ายังทำงานอยู่
            time.sleep(5)
            continue

        print(f"\n\n⚡ Found {len(df)} new logs! Analyzing...")

        # --- B. AI Process ---
        df["query_text"] = df["query_text"].fillna("")
        X = vectorizer.transform(df["query_text"])
        probs = model.predict_proba(X)
        
        df["risk_score"] = (probs[:, 1] * 100).round(2)

        def classify(risk):
            if risk < 60: return "Benign"
            elif risk < 85: return "Suspicious"
            else: return "SQL Injection"

        df["result"] = df["risk_score"].apply(classify)

        # --- C. Update Database ---
        update_sql = text("""
            UPDATE sqli_log
            SET risk_score = :risk_score, result = :result
            WHERE log_id = :log_id
        """)

        data_to_update = df[["log_id", "risk_score", "result"]].to_dict(orient="records")

        with engine.begin() as conn:
            conn.execute(update_sql, data_to_update)

        # --- D. Alert Report ---
        danger = df[df["risk_score"] >= 85]
        if not danger.empty:
            print("\n🚨 ALERT: MALICIOUS QUERY DETECTED!")
            for _, row in danger.iterrows():
                print(f"   [ID: {row['log_id']}] Score: {row['risk_score']} | Query: {row['query_text']}")
        else:
            print(f"✅ Analyzed {len(df)} logs. All clean.")

    except Exception as e:
        print(f"\n❌ Error in loop: {e}")
        time.sleep(5) # พักก่อนลองใหม่