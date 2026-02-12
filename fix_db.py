import os
from sqlalchemy import create_engine, text

# ตั้งค่า Connection (ใช้ค่าเดิมของคุณ)
DB_USER = os.getenv("DB_USER", "s6610210716")
DB_PASS = os.getenv("DB_PASS", "s6610210716")
DB_HOST = os.getenv("DB_HOST", "172.25.2.22")
DB_PORT = os.getenv("DB_PORT", "1521")
DB_SERVICE = os.getenv("DB_SERVICE", "XEPDB1")

DB_URL = f"oracle+oracledb://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/?service_name={DB_SERVICE}"

engine = create_engine(DB_URL)

def add_column():
    print("🔧 Fixing Database...")
    sql = text("ALTER TABLE sqli_log ADD created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    
    try:
        with engine.begin() as conn:
            conn.execute(sql)
        print("✅ Success! Added 'created_at' column.")
    except Exception as e:
        if "ORA-01430" in str(e): # Error code ถ้ามีคอลัมน์อยู่แล้ว
            print("ℹ️ Column 'created_at' already exists.")
        else:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    add_column()