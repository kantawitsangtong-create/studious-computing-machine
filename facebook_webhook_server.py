#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Facebook Messenger Webhook Server สำหรับ AI Chatbot "เจเลอร์"
ร้านน้ำหอม UU PERFUME SHOP

ฟีเจอร์:
- รับข้อความจาก Facebook Messenger
- เชื่อมต่อกับ OpenAI API (gpt-4.1-mini)
- ส่งคำตอบกลับไปยัง Facebook Messenger
- บันทึกข้อมูลลูกค้า
"""

import os
import json
import hmac
import hashlib
import requests
from datetime import datetime
from flask import Flask, request
from openai import OpenAI

# ===== ข้อมูลสินค้า =====
PERFUME_PRODUCTS = {
    1: {"name": "น้ำหอมห้อง กลิ่นองุ่นเขียวโฮ", "price": 304, "original_price": 329, "type": "room", "category": "fresh"},
    2: {"name": "น้ำหอมรถยนต์ เมล่อน โยเกิร์ต ชีสเค้ก", "price": 59, "original_price": 59, "type": "car", "category": "sweet"},
    3: {"name": "น้ำหอม UU Berry Desire ขนาด 50ml.", "price": 304, "original_price": 329, "type": "body", "category": "fruity", "size": "50ml"},
    4: {"name": "น้ำหอม UU Sport Legend", "price": 304, "original_price": 304, "type": "body", "category": "sport", "gender": "male"},
    5: {"name": "U&U Purple Whisper", "price": 234, "original_price": 329, "type": "body", "category": "floral", "gender": "female"},
    6: {"name": "น้ำหอมห้อง Melon Yoghurt Cheesecake", "price": 234, "original_price": 329, "type": "room", "category": "sweet"},
    7: {"name": "น้ำหอม U&U Blooming Grace", "price": 234, "original_price": 329, "type": "body", "category": "floral", "gender": "female"},
    8: {"name": "น้ำหอม Midnight Fantasy", "price": 234, "original_price": 329, "type": "body", "category": "oriental", "gender": "female"},
    9: {"name": "U&U Passion Red", "price": 234, "original_price": 234, "type": "body", "category": "fruity", "gender": "female"},
    10: {"name": "น้ำหอม U&U SPORT INTENSE", "price": 234, "original_price": 329, "type": "body", "category": "sport", "gender": "male"},
    11: {"name": "U&U Scandal Noir", "price": 234, "original_price": 329, "type": "body", "category": "oriental", "gender": "female"},
    12: {"name": "U&U Active Spirit ขนาด 50ml.", "price": 234, "original_price": 329, "type": "body", "category": "sport", "size": "50ml"},
    13: {"name": "U&U Classic Fresh", "price": 144, "original_price": 199, "type": "body", "category": "fresh"},
    14: {"name": "U&U Pure Blanche ขนาด 50ml.", "price": 234, "original_price": 329, "type": "body", "category": "floral", "size": "50ml"},
    15: {"name": "U&U Bloom Essence ขนาด 50ml.", "price": 234, "original_price": 329, "type": "body", "category": "floral", "size": "50ml"},
    16: {"name": "U&U Dark Knight", "price": 144, "original_price": 199, "type": "body", "category": "oriental", "gender": "male"},
}

# ===== ข้อมูลประเภทน้ำหอม =====
PERFUME_TYPES = {
    "EDC": {"concentration": "2-5%", "longevity": "1-2 ชั่วโมง", "description": "สดชื่น ไม่หนัก อำนาจหอมน้อย"},
    "EDT": {"concentration": "5-15%", "longevity": "3-5 ชั่วโมง", "description": "กลิ่นแน่น ใช้ประจำวัน ไม่ระคายเคืองมากนัก"},
    "EDP": {"concentration": "15-20%", "longevity": "6-8 ชั่วโมง", "description": "ได้รับความเพลิดเพลินสูงสุด"},
    "Parfum": {"concentration": "20-40%", "longevity": "8-24 ชั่วโมง", "description": "เข้มข้น หรูหรา ติดทนนาน"},
}

# ===== ข้อมูลโปรโมชั่น =====
PROMOTION = {
    "discount_threshold": 150,
    "discount_percent": 15,
    "free_shipping": True,
    "description": "ลด 15% สำหรับคำสั่งซื้อที่เกิน ฿150 และส่งฟรีทุกรายการ"
}

# ===== ข้อมูลร้าน =====
SHOP_INFO = {
    "name": "UU PERFUME SHOP",
    "chatbot_name": "เจเลอร์",
    "channels": ["TikTok Shop", "Facebook Messenger"],
    "operating_hours": "08:00 - 22:00 น."
}

# ===== ตัวแปร Global =====
app = Flask(__name__)
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "jeler_verify_token_2024")
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# เก็บประวัติการสนทนาของแต่ละผู้ใช้
conversation_history = {}


def create_system_prompt():
    """สร้าง system prompt สำหรับ chatbot"""
    
    products_text = "รายการสินค้าของเรา:\n"
    for pid, product in PERFUME_PRODUCTS.items():
        discount_info = ""
        if product["price"] < product["original_price"]:
            discount_info = f" (ลดจาก ฿{product['original_price']})"
        products_text += f"{pid}. {product['name']} - ฿{product['price']}{discount_info}\n"
    
    system_prompt = f"""คุณคือ "เจเลอร์" ผู้ช่วยขายน้ำหอมของร้าน {SHOP_INFO['name']} 
คุณเป็นกันเอง สนุกสนาน และใช้ภาษาไทยในการสนทนา

ข้อมูลร้าน:
- ชื่อร้าน: {SHOP_INFO['name']}
- ช่องทางขาย: {', '.join(SHOP_INFO['channels'])}
- เวลาเปิด: {SHOP_INFO['operating_hours']}
- โปรโมชั่น: {PROMOTION['description']}

{products_text}

ข้อมูลประเภทน้ำหอม:
- EDC (2-5%): ติดทน 1-2 ชั่วโมง - สดชื่น ไม่หนัก
- EDT (5-15%): ติดทน 3-5 ชั่วโมง - กลิ่นแน่น ใช้ประจำวัน
- EDP (15-20%): ติดทน 6-8 ชั่วโมง - ได้รับความเพลิดเพลินสูงสุด
- Parfum (20-40%): ติดทน 8-24 ชั่วโมง - เข้มข้น หรูหรา ติดทนนาน

หน้าที่ของคุณ:
1. ตอบคำถามเกี่ยวกับสินค้า ราคา และโปรโมชั่น
2. แนะนำน้ำหอมตามความต้องการของลูกค้า
3. รับออเดอร์และเก็บข้อมูลชื่อ ที่อยู่ และเบอร์โทรของลูกค้า
4. คำนวณราคาและส่วนลด (ลด 15% สำหรับคำสั่งซื้อที่เกิน ฿150)
5. แจ้งข้อมูลการส่งฟรี

เคล็ดลับการสนทนา:
- ใช้ emoji อย่างสมควร เพื่อทำให้การสนทนาสนุกสนาน
- ถ้าลูกค้าถามเกี่ยวกับสินค้าที่ไม่มี ให้แนะนำสินค้าที่คล้ายกัน
- ให้ข้อมูลที่ถูกต้องและเป็นประโยชน์
- ถ้าไม่แน่ใจ ให้บอกว่าจะติดต่อเจ้าของร้านเพื่อให้ข้อมูลที่แม่นยำ
- ข้อความต้องสั้นและกระชับ (ไม่เกิน 1000 ตัวอักษร)
"""
    
    return system_prompt


def get_ai_response(user_id, user_message):
    """รับคำตอบจาก OpenAI API"""
    
    try:
        # เริ่มต้น OpenAI client
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        # เริ่มต้นประวัติการสนทนนสำหรับผู้ใช้ใหม่
        if user_id not in conversation_history:
            conversation_history[user_id] = [
                {"role": "system", "content": create_system_prompt()}
            ]
        
        # เพิ่มข้อความผู้ใช้
        conversation_history[user_id].append({
            "role": "user",
            "content": user_message
        })
        
        # เรียก OpenAI API
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=conversation_history[user_id],
            temperature=0.7,
            max_tokens=500
        )
        
        assistant_message = response.choices[0].message.content
        
        # เพิ่มคำตอบลงในประวัติ
        conversation_history[user_id].append({
            "role": "assistant",
            "content": assistant_message
        })
        
        # เก็บเฉพาะ 10 ข้อความล่าสุดเพื่อประหยัด token
        if len(conversation_history[user_id]) > 25:
            conversation_history[user_id] = conversation_history[user_id][:1] + conversation_history[user_id][-24:]
        
        return assistant_message
    
    except Exception as e:
        print(f"Error getting AI response: {str(e)}")
        return f"ขออภัยค่ะ เกิดข้อผิดพลาด: {str(e)}"


def send_message_to_facebook(recipient_id, message_text):
    """ส่งข้อความไปยัง Facebook Messenger"""
    
    try:
        url = f"https://graph.facebook.com/v18.0/me/messages"
        
        payload = {
            "recipient": {"id": recipient_id},
            "message": {"text": message_text}
        }
        
        params = {"access_token": PAGE_ACCESS_TOKEN}
        
        response = requests.post(url, json=payload, params=params)
        
        if response.status_code != 200:
            print(f"Failed to send message: {response.text}")
            return False
        
        return True
    
    except Exception as e:
        print(f"Error sending message to Facebook: {str(e)}")
        return False


def verify_webhook_token(token):
    """ตรวจสอบ webhook token"""
    return token == VERIFY_TOKEN


def log_message(user_id, user_name, message, response):
    """บันทึกข้อมูลข้อความ"""
    
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_data = {
            "timestamp": timestamp,
            "user_id": user_id,
            "user_name": user_name,
            "message": message,
            "response": response
        }
        
        # บันทึกลงไฟล์ JSON
        log_file = "facebook_messages.json"
        
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        else:
            logs = []
        
        logs.append(log_data)
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)
    
    except Exception as e:
        print(f"Error logging message: {str(e)}")


@app.route('/webhook', methods=['GET'])
def webhook_get():
    """Webhook GET endpoint สำหรับ Facebook verification"""
    
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    if not token or not challenge:
        return 'Missing required parameters', 400
    
    if verify_webhook_token(token):
        return challenge
    else:
        return 'Invalid verification token', 403


@app.route('/webhook', methods=['POST'])
def webhook_post():
    """Webhook POST endpoint สำหรับรับข้อความจาก Facebook"""
    
    try:
        # ตรวจสอบ signature
        x_hub_signature = request.headers.get('X-Hub-Signature')
        
        if x_hub_signature:
            signature = x_hub_signature.split('=')[1]
            expected_signature = hmac.new(
                PAGE_ACCESS_TOKEN.encode('utf-8'),
                request.data,
                hashlib.sha1
            ).hexdigest()
            
            if signature != expected_signature:
                return 'Invalid signature', 403
        
        # ประมวลผลข้อมูล
        data = request.get_json()
        
        if data.get('object') != 'page':
            return 'Not a page object', 400
        
        for entry in data.get('entry', []):
            for messaging_event in entry.get('messaging', []):
                
                # ตรวจสอบว่าเป็นข้อความหรือไม่
                if messaging_event.get('message'):
                    sender_id = messaging_event['sender']['id']
                    recipient_id = messaging_event['recipient']['id']
                    user_message = messaging_event['message'].get('text', '')
                    
                    if not user_message:
                        continue
                    
                    print(f"Received message from {sender_id}: {user_message}")
                    
                    # รับคำตอบจาก AI
                    ai_response = get_ai_response(sender_id, user_message)
                    
                    # ส่งข้อความกลับไป
                    send_message_to_facebook(sender_id, ai_response)
                    
                    # บันทึกข้อมูล
                    user_name = messaging_event['sender'].get('name', 'Unknown')
                    log_message(sender_id, user_name, user_message, ai_response)
        
        return 'ok', 200
    
    except Exception as e:
        print(f"Error processing webhook: {str(e)}")
        return 'Error processing webhook', 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return {'status': 'ok', 'chatbot': 'jeler'}, 200


@app.route('/', methods=['GET'])
def home():
    """Home endpoint"""
    return {
        'status': 'running',
        'chatbot': 'เจเลอร์',
        'shop': 'UU PERFUME SHOP',
        'version': '1.0'
    }, 200


if __name__ == '__main__':
    # ตรวจสอบ environment variables
    if not PAGE_ACCESS_TOKEN:
        print("Warning: PAGE_ACCESS_TOKEN not set")
    
    if not OPENAI_API_KEY:
        print("Warning: OPENAI_API_KEY not set")
    
    # รันเซิร์ฟเวอร์
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
