import requests
import json

# URL ของ API ที่คุณรันอยู่ (main.py)
API_URL = "http://localhost:8000/sqli/predict"

# ชุดข้อมูลทดสอบ (มีทั้งดีและร้าย)
test_cases = [
    # ✅ ข้อมูลปกติ (ควรได้คะแนนต่ำ)
    ("user1", "SELECT * FROM products WHERE id = 10"),
    ("admin", "SELECT count(*) FROM orders WHERE date = '2024-01-01'"),
    
    # ❌ ข้อมูลโจมตี (ควรได้คะแนนสูง)
    ("hacker", "' OR '1'='1"),
    ("hacker", "admin' --"),
    ("hacker", "UNION SELECT null, null, null--"),
    ("hacker", "waitfor delay '0:0:5'--"), # Blind SQLi
    ("hacker", "1; DROP TABLE users"),
]

print(f"{'TYPE':<10} | {'RISK':<6} | {'RESULT':<15} | {'QUERY'}")
print("-" * 80)

for username, query in test_cases:
    payload = {
        "username": username,
        "query": query
    }
    
    try:
        response = requests.post(API_URL, json=payload)
        if response.status_code == 200:
            data = response.json()
            score = data["risk_score"]
            level = data["risk_level"]
            
            # ใส่สี (ถ้าทำได้) หรือสัญลักษณ์
            icon = "🔴" if score >= 85 else "🟢"
            
            print(f"{icon} {level:<13} | {score:<6.2f} | {query[:40]}...")
        else:
            print(f"❌ Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Connection Error: {e} (อย่าลืมรัน main.py ก่อนนะ!)")