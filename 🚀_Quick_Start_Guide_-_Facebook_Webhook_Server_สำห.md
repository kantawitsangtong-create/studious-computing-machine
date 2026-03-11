# 🚀 Quick Start Guide - Facebook Webhook Server สำหรับ "เจเลอร์"

## 📋 สรุปข้อมูลที่สำคัญ

```
🌸 AI Chatbot: เจเลอร์
🏪 ร้าน: UU PERFUME SHOP
📱 Facebook Page: U&U Perfume (ID: 801864826340227)
🔐 Verify Token: jeler_verify_token_2024
```

---

## ⚡ 3 ขั้นตอนหลักในการ Deploy

### ขั้นตอนที่ 1: Push ไฟล์ขึ้น GitHub (5 นาที)

```bash
# 1. สร้าง Repository บน GitHub
# ไปที่ https://github.com/new
# ตั้งชื่อ: jeler-facebook-webhook

# 2. Push ไฟล์
cd /home/ubuntu
git init
git add facebook_webhook_server.py requirements.txt Procfile runtime.txt .env.example
git commit -m "Jeler Facebook Webhook Server"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/jeler-facebook-webhook.git
git push -u origin main
```

### ขั้นตอนที่ 2: Deploy ขึ้น Render.com (5 นาที)

1. ไปที่ https://render.com
2. ลงทะเบียนหรือเข้าสู่ระบบ
3. คลิก "New +" → "Web Service"
4. เชื่อมต่อ GitHub Repository
5. ตั้งค่า:
   - **Name**: `jeler-webhook`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn facebook_webhook_server:app`

6. **เพิ่ม Environment Variables**:
   ```
   VERIFY_TOKEN=jeler_verify_token_2024
   PAGE_ACCESS_TOKEN=<ได้จาก Facebook>
   OPENAI_API_KEY=<ของคุณ>
   PORT=5000
   ```

7. คลิก "Create Web Service"
8. รอให้ Deploy เสร็จ (2-5 นาที)

### ขั้นตอนที่ 3: ตั้งค่า Facebook App (5 นาที)

1. ไปที่ https://developers.facebook.com/apps/1697884401618679
2. ไปที่ **Messenger** → **Settings**
3. ใน "Webhooks" section:
   - **Callback URL**: `https://jeler-webhook.onrender.com/webhook`
   - **Verify Token**: `jeler_verify_token_2024`
   - คลิก "Verify and Save"

4. ใน "Manage Subscriptions":
   - เลือก Page: U&U Perfume
   - เลือก Events: `messages`, `messaging_postbacks`, `messaging_optins`
   - คลิก "Subscribe"

5. ได้ **Page Access Token** แล้วเพิ่มลงใน Render.com

---

## ✅ ทดสอบการทำงาน

### ทดสอบ Webhook

```bash
# ทดสอบ Verification
curl "https://jeler-webhook.onrender.com/webhook?hub.mode=subscribe&hub.challenge=test&hub.verify_token=jeler_verify_token_2024"

# ทดสอบ Health Check
curl https://jeler-webhook.onrender.com/health
```

### ทดสอบจาก Facebook Messenger

1. ไปที่ Facebook Page: **U&U Perfume**
2. ส่งข้อความ เช่น: "สวัสดีค่ะ มีน้ำหอมกลิ่นไหนบ้างคะ"
3. ควรได้คำตอบจาก "เจเลอร์" ภายใน 2-3 วินาที

---

## 📍 Webhook URL และ Verify Token

หลังจาก Deploy สำเร็จ:

```
✅ Webhook URL: https://jeler-webhook.onrender.com/webhook
✅ Verify Token: jeler_verify_token_2024
```

---

## 🔑 ข้อมูลที่ต้องเก็บ

```
Facebook App ID: 1697884401618679
Page ID: 801864826340227
Verify Token: jeler_verify_token_2024
Page Access Token: [ใส่ token ของคุณ]
Webhook URL: https://jeler-webhook.onrender.com/webhook
Render.com Service URL: https://jeler-webhook.onrender.com
```

---

## 📚 เอกสารเพิ่มเติม

- **DEPLOYMENT_GUIDE.md** - คู่มือการ Deploy รายละเอียด
- **FACEBOOK_APP_SETUP.md** - คู่มือการตั้งค่า Facebook App
- **README_JELER_CHATBOT.md** - ข้อมูลเกี่ยวกับ AI Chatbot

---

## 🆘 Troubleshooting

| ปัญหา | วิธีแก้ไข |
|--------|---------|
| Webhook Verification ล้มเหลว | ตรวจสอบ Verify Token และ Webhook URL |
| ไม่ได้รับข้อความ | ตรวจสอบ Page Access Token และ Subscriptions |
| Chatbot ไม่ตอบ | ตรวจสอบ OPENAI_API_KEY และ Logs |

---

## 🎯 ขั้นตอนต่อไป

- [ ] Push ไฟล์ขึ้น GitHub
- [ ] Deploy ขึ้น Render.com
- [ ] ตั้งค่า Facebook App Webhook
- [ ] ทดสอบการทำงาน
- [ ] ติดตามประสิทธิภาพ

---

**ทำเสร็จแล้ว! 🎉 Webhook Server พร้อมใช้งาน**

สำหรับคำถามเพิ่มเติม ดูที่เอกสารรายละเอียดหรือติดต่อผ่าน Facebook Messenger
