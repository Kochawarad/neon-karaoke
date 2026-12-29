# Neon Karaoke
เว็บคาราโอเกะภาษาไทย ดัดแปลงแนวคิดจาก [WaterMusic](https://github.com/Tonwalter888/WaterMusic) โดย Tonwalter888 (GPL-3.0-or-later). This implementation is released under GPL-3.0-or-later: https://www.gnu.org/licenses/gpl-3.0.html

## รันในเครื่อง
pip install -r requirements.txt
python app.py
เปิด http://localhost:8080

## Deploy
ใช้บริการ Python ที่รองรับ Flask และ HTTPS เช่น Render:
- สร้าง Web Service จาก repository
- Build: pip install -r requirements.txt
- Start: gunicorn --workers 1 --threads 8 app:app
- เลือก persistent disk หากต้องการเก็บห้องถาวร (ฟรีอาจไม่มี)
- ใช้ instance เดียว ไม่เช่นนั้นฐานข้อมูลและการเล่นจะไม่ตรงกัน
- เปิด URL แล้วสร้างห้อง สแกน QR บนจอด้วยมือถือ

## ข้อจำกัด
- ซิงก์คิวด้วย polling 1.5 วินาที ไม่ใช่ WebSocket
- ไม่ใช้ YouTube Data API; รับเฉพาะลิงก์ ไม่รองรับค้นหาชื่อเพลง
- วิดีโอบางรายการไม่อนุญาตให้ฝัง; ต้องเปิดเสียง/กดเล่นเองตามนโยบายเบราว์เซอร์
- ฐานข้อมูล SQLite อยู่ในโฟลเดอร์ทำงาน ถ้า host ลบไฟล์เมื่อ restart ห้องจะหาย
- ไม่ได้ทดสอบการใช้งานหลายเครื่องหรือ deploy จริง
- อย่าใช้รหัสผ่านซ้ำกับบริการอื่น
