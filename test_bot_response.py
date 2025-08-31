#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script test Bot Response đơn giản
"""

import requests
import json
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_GROUP_ID

def test_bot_response():
    """Test bot có thể gửi tin nhắn không"""
    try:
        print("🧪 Test Bot Response...")
        
        # Gửi tin nhắn test
        message = "🤖 Bot đang hoạt động! Gửi lệnh: /start, /status, /help, /logs"
        
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_GROUP_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Bot đã gửi tin nhắn thành công!")
            print(f"   📱 Message ID: {result['result']['message_id']}")
            print(f"   💬 Nội dung: {message}")
            
            # Kiểm tra bot có thể đọc tin nhắn không
            check_bot_reading()
            
        else:
            print(f"❌ Bot không thể gửi tin nhắn: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Lỗi: {e}")

def check_bot_reading():
    """Kiểm tra bot có thể đọc tin nhắn không"""
    try:
        print("\n🔍 Kiểm tra bot có thể đọc tin nhắn...")
        
        # Lấy updates mới nhất
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
        response = requests.get(url)
        
        if response.status_code == 200:
            updates = response.json()
            if updates.get('ok') and updates.get('result'):
                print(f"✅ Bot có thể đọc tin nhắn")
                print(f"   📊 Số updates: {len(updates['result'])}")
                
                # Hiển thị tin nhắn mới nhất
                latest_msg = updates['result'][-1]
                if 'message' in latest_msg:
                    msg = latest_msg['message']
                    user = msg.get('from', {})
                    print(f"   📱 Tin nhắn mới nhất: {user.get('first_name', 'Unknown')}: {msg.get('text', 'No text')}")
            else:
                print("ℹ️ Không có updates mới")
        else:
            print(f"❌ Không thể lấy updates: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Lỗi: {e}")

def test_bot_commands():
    """Test gửi lệnh và kiểm tra"""
    try:
        print("\n🧪 Test Bot Commands...")
        
        commands = ["/start", "/status", "/help", "/logs"]
        
        for cmd in commands:
            print(f"📱 Gửi lệnh: {cmd}")
            
            # Gửi lệnh test
            message = f"🧪 TEST COMMAND: {cmd}"
            
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            data = {
                "chat_id": TELEGRAM_GROUP_ID,
                "text": message,
                "parse_mode": "HTML"
            }
            
            response = requests.post(url, json=data)
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Đã gửi: {cmd}")
                print(f"   📱 Message ID: {result['result']['message_id']}")
            else:
                print(f"   ❌ Lỗi gửi {cmd}: {response.status_code}")
            
            print()
            
    except Exception as e:
        print(f"❌ Lỗi: {e}")

if __name__ == "__main__":
    print("🧪 TEST BOT RESPONSE")
    print("=" * 40)
    
    if TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN":
        print("❌ Chưa cấu hình TELEGRAM_BOT_TOKEN!")
    elif TELEGRAM_GROUP_ID == "YOUR_GROUP_ID":
        print("❌ Chưa cấu hình TELEGRAM_GROUP_ID!")
    else:
        print(f"✅ Token: {TELEGRAM_BOT_TOKEN[:20]}...")
        print(f"✅ Group ID: {TELEGRAM_GROUP_ID}")
        
        test_bot_response()
        test_bot_commands()
        
        print("\n🏁 Test hoàn thành!")
        print("\n📋 Kết luận:")
        print("• Nếu bot gửi tin nhắn được: Bot hoạt động bình thường")
        print("• Nếu bot không phản hồi lệnh: Cần thêm logic xử lý lệnh")
        print("• Bot hiện tại chỉ có thể gửi tin nhắn, chưa xử lý lệnh")
