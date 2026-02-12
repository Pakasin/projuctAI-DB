from sqlalchemy import create_engine, text

engine = create_engine(
    "oracle+oracledb://s6610210716:s6610210716@172.25.2.22:1521/?service_name=XEPDB1"
)

print("START CONNECT")

with engine.connect() as conn:
    result = conn.execute(text("SELECT USER FROM dual"))
    print("CONNECTED AS:", result.scalar())
