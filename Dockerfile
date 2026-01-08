# ใช้ Python image ที่เบาและเสถียร
FROM python:3.12-slim

# ตั้งค่า Working Directory
WORKDIR /app

# ติดตั้ง Dependencies ที่จำเป็นสำหรับระบบ
RUN apt-get update && apt-get install -y \
    build-essential \
    libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/*

# คัดลอกไฟล์ Requirements และติดตั้ง
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# คัดลอกโค้ดทั้งหมดเข้า Container
COPY . .

# เปิดพอร์ต 8000
EXPOSE 8000

# คำสั่งรัน Server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
