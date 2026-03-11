# 📚 คู่มือการ Deploy Facebook Webhook Server ขึ้น Render.com

## 🎯 ขั้นตอนการ Deploy

### ขั้นตอนที่ 1: เตรียมไฟล์บน GitHub

1. **สร้าง Repository บน GitHub**
   - ไปที่ https://github.com/new
   - ตั้งชื่อ Repository เช่น `jeler-facebook-webhook`
   - เลือก "Public" หรือ "Private"
   - คลิก "Create repository"

2. **Push ไฟล์ขึ้น GitHub**
   ```bash
   cd /home/ubuntu
   git init
   git add facebook_webhook_server.py requirements.txt Procfile runtime.txt .env.example
   git commit -m "Initial commit: Jeler Facebook Webhook Server"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/jeler-facebook-webhook.git
   git push -u origin main
   ```

### ขั้นตอนที่ 2: สร้าง Service บน Render.com

1. **เข้าสู่ Render.com**
   - ไปที่ https://render.com
   - ลงทะเบียนหรือเข้าสู่ระบบ

2. **สร้าง New Web Service**
   - คลิก "New +" → "Web Service"
   - เชื่อมต่อ GitHub repository
   - เลือก Repository `jeler-facebook-webhook`

3. **ตั้งค่า Service**
   - **Name**: `jeler-webhook` (หรือชื่ออื่น)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn facebook_webhook_server:app`

4. **ตั้งค่า Environment Variables**
   - คลิก "Advanced" → "Add Environment Variable"
   - เพิ่มตัวแปรต่อไปนี้:
     ```
     VERIFY_TOKEN=jeler_verify_token_2024
     PAGE_ACCESS_TOKEN=your_facebook_page_access_token_here
     OPENAI_API_KEY=your_openai_api_key_here
     PORT=5000
     ```

5. **Deploy**
   - คลิก "Create Web Service"
   - รอให้ Deploy เสร็จ (ประมาณ 2-5 นาที)

### ขั้นตอนที่ 3: ได้ Webhook URL

หลังจาก Deploy สำเร็จ:
- Render.com จะให้ URL เช่น: `https://jeler-webhook.onrender.com`
- Webhook URL สำหรับ Facebook: `https://jeler-webhook.onrender.com/webhook`

---

## 🔐 การตั้งค่า Facebook App

### ขั้นตอนที่ 1: สร้าง Facebook App

1. ไปที่ https://developers.facebook.com/apps
2. คลิก "Create App"
3. เลือก "Business" type
4. กรอกข้อมูล App

### ขั้นตอนที่ 2: ตั้งค่า Messenger

1. ไปที่ "Add Product" → "Messenger"
2. เลือก Page: "U&U Perfume" (Page ID: 801864826340227)
3. ไปที่ "Settings" → "Webhooks"

### ขั้นตอนที่ 3: ตั้งค่า Webhook

1. **Callback URL**: `https://jeler-webhook.onrender.com/webhook`
2. **Verify Token**: `jeler_verify_token_2024`
3. คลิก "Verify and Save"

### ขั้นตอนที่ 4: ตั้งค่า Subscription

1. ไปที่ "Webhooks" → "Manage Subscriptions"
2. เลือก Page: "U&U Perfume"
3. เลือก Events:
   - `messages`
   - `messaging_postbacks`
   - `messaging_optins`

### ขั้นตอนที่ 5: ได้ Page Access Token

1. ไปที่ "Messenger" → "Settings"
2. หา "Page Access Token" ในส่วน "Access Tokens"
3. คัดลอก Token และเพิ่มลงใน Render.com Environment Variables

---

## 📋 ตัวแปร Environment ที่ต้องใช้

| ตัวแปร | คำอธิบาย | ตัวอย่าง |
|--------|---------|---------|
| `VERIFY_TOKEN` | Token สำหรับ Webhook Verification | `jeler_verify_token_2024` |
| `PAGE_ACCESS_TOKEN` | Facebook Page Access Token | `EAABs...` |
| `OPENAI_API_KEY` | OpenAI API Key | `sk-...` |
| `PORT` | Port ที่เซิร์ฟเวอร์รัน | `5000` |

---

## ✅ ทดสอบการทำงาน

### ทดสอบ Webhook

1. **ทดสอบ GET (Verification)**
   ```bash
   curl "https://jeler-webhook.onrender.com/webhook?hub.mode=subscribe&hub.challenge=test&hub.verify_token=jeler_verify_token_2024"
   ```
   ควรได้ response: `test`

2. **ทดสอบ Health Check**
   ```bash
   curl https://jeler-webhook.onrender.com/health
   ```
   ควรได้ response: `{"status": "ok", "chatbot": "jeler"}`

### ทดสอบจาก Facebook Messenger

1. ไปที่ Facebook Page "U&U Perfume"
2. ส่งข้อความทดสอบ เช่น "สวัสดีค่ะ"
3. ควรได้คำตอบจาก Chatbot "เจเลอร์"

---

## 🔍 Troubleshooting

### ปัญหา: Webhook Verification ล้มเหลว

**วิธีแก้ไข**:
- ตรวจสอบ `VERIFY_TOKEN` ว่าตรงกับที่ตั้งค่าใน Facebook App
- ตรวจสอบ Webhook URL ว่าถูกต้อง

### ปัญหา: ไม่ได้รับข้อความจาก Facebook

**วิธีแก้ไข**:
- ตรวจสอบ `PAGE_ACCESS_TOKEN` ว่าถูกต้อง
- ตรวจสอบ Webhook Subscriptions ว่าเลือก Events ถูกต้อง
- ดูที่ Render.com Logs เพื่อหาข้อผิดพลาด

### ปัญหา: Chatbot ไม่ตอบข้อความ

**วิธีแก้ไข**:
- ตรวจสอบ `OPENAI_API_KEY` ว่าถูกต้อง
- ตรวจสอบ OpenAI API quota
- ดูที่ Render.com Logs เพื่อหาข้อผิดพลาด

---

## 📊 ดูข้อมูล Logs

### บน Render.com

1. ไปที่ Service: `jeler-webhook`
2. คลิก "Logs"
3. ดูข้อมูล real-time logs

### ดูข้อมูลข้อความที่บันทึก

ไฟล์ `facebook_messages.json` จะบันทึกข้อมูลข้อความทั้งหมด:
```bash
# ดูไฟล์ logs
cat facebook_messages.json | python3 -m json.tool
```

---

## 🚀 ขั้นตอนต่อไป

1. ✅ Deploy Webhook Server ขึ้น Render.com
2. ✅ ตั้งค่า Facebook App Webhook
3. ✅ ทดสอบการส่งข้อความ
4. ✅ ตรวจสอบ Logs และปรับแต่ง
5. 📈 ติดตามประสิทธิภาพและปรับปรุง

---

## 📞 ช่องทางติดต่อ

- **Facebook Page**: U&U Perfume
- **TikTok Shop**: UU PERFUME SHOP
- **Chatbot**: เจเลอร์

---

**สร้างโดย**: Manus AI Agent  
**วันที่**: March 2026  
**เวอร์ชัน**: 1.0
