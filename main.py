from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api_sqli import router as sqli_router

app = FastAPI(
    title="AI DB Security API",
    description="API for detecting SQL Injection using Machine Learning",
    version="1.0.0"
)

# ============================
# 1. CORS CONFIGURATION (สำคัญมาก)
# ============================
# อนุญาตให้ Frontend หรือเครื่องอื่นเรียกใช้ API นี้ได้
# ถ้าไม่ใส่ บราวเซอร์จะบล็อคการเชื่อมต่อข้ามโดเมน
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ใน Production ควรเปลี่ยน "*" เป็น IP ของ Frontend จริง
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================
# 2. INCLUDE ROUTERS
# ============================
app.include_router(sqli_router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "AI DB Security API is running. Go to /docs for Swagger UI."
    }

# ============================
# 3. AUTO RUN (Optional)
# ============================
# เพิ่มส่วนนี้เพื่อให้กด Run ไฟล์นี้ได้เลยโดยไม่ต้องพิมพ์คำสั่ง uvicorn
if __name__ == "__main__":
    import uvicorn
    # host="0.0.0.0" คือเปิดให้เครื่องอื่นในวง LAN เข้ามาได้
    uvicorn.run(app, host="0.0.0.0", port=8000)