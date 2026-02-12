from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import joblib
import os
import logging

# ลอง import ฟังก์ชัน log ถ้าไม่มีให้ข้ามไป (กัน Code พังถ้าไฟล์ db.py ไม่พร้อม)
try:
    from db import insert_log
except ImportError:
    insert_log = None

# ตั้งค่า Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sqli", tags=["SQL Injection"])

# --- LOAD MODEL & CONFIG ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "sqli_model.pkl")
VECT_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")

model = None
vectorizer = None

# โหลด Model อย่างระมัดระวัง
try:
    if os.path.exists(MODEL_PATH) and os.path.exists(VECT_PATH):
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECT_PATH)
        print("✅ AI Model Loaded Successfully")
    else:
        print(f"⚠️ Model files not found at {BASE_DIR}. Prediction will fail.")
except Exception as e:
    print(f"❌ Error loading model: {e}")

# --- INPUT SCHEMA ---
class SQLRequest(BaseModel):
    username: str
    # จำกัดความยาว Query เพื่อกัน DoS (เช่นไม่เกิน 10,000 ตัวอักษร)
    query: str = Field(..., max_length=10000, description="SQL Query to analyze")

# --- API ENDPOINT ---
@router.post("/predict")
def predict_sqli(req: SQLRequest):
    # เช็คว่าโมเดลพร้อมไหม
    if not model or not vectorizer:
        raise HTTPException(status_code=503, detail="AI Model is not loaded.")

    try:
        # 1. Vectorize & Predict
        X = vectorizer.transform([req.query])
        prob = model.predict_proba(X)[0] # คืนค่าเป็น [prob_0, prob_1]
        
        # สมมติว่า class 1 คือ SQLi
        risk_score = float(prob[1]) * 100 

        # 2. Risk Logic
        if risk_score < 60:
            level = "Benign"
        elif risk_score < 85:
            level = "Suspicious"
        else:
            level = "SQL Injection"

        # 3. Logging to Database (Safe Mode)
        if insert_log:
            try:
                insert_log(
                    username=req.username,
                    query=req.query,
                    result=level,
                    risk=round(risk_score, 2)
                )
            except Exception as db_err:
                # ถ้า DB ล่ม แค่แจ้งเตือนใน Console แต่ยังต้องคืนค่าผลลัพธ์ให้ User ได้อยู่
                logger.error(f"Failed to log to DB: {db_err}")

        # 4. Return Result
        return {
            "status": "success",
            "username": req.username,
            "query": req.query[:100] + "..." if len(req.query) > 100 else req.query, # ตัด Query ยาวๆ ตอนแสดงผลกลับ
            "risk_score": round(risk_score, 2),
            "risk_level": level
        }

    except Exception as e:
        logger.error(f"Prediction Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Processing Error")