from sqlalchemy import create_engine, text

engine = create_engine(
    "oracle+oracledb://s6610210716:s6610210716@172.25.2.22:1521/?service_name=XEPDB1"
)

with engine.connect() as conn:
    conn.execute(text("""
        INSERT INTO APP_DB_SECURITY_LOG
        (USERNAME, IP_ADDRESS, ACTION, QUERY_TEXT, AI_RESULT, RISK_SCORE)
        VALUES ('test_api', '127.0.0.1', 'QUERY', 'SELECT * FROM users', 'Benign', 5)
    """))
    conn.commit()

print("INSERT OK")
