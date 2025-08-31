#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Machine Monitoring System
"""

import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_GROUP_ID

def send_telegram_message(message, parse_mode="HTML"):
    """Gửi tin nhắn qua Telegram"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_GROUP_ID,
            "text": message,
            "parse_mode": parse_mode
        }
        
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            return result['result']['message_id']
        else:
            print(f"❌ Lỗi gửi tin nhắn: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return None

def test_machine_monitoring():
    """Test Machine Monitoring System"""
    print("🧪 TEST MACHINE MONITORING SYSTEM")
    print("=" * 50)
    
    # Test 1: Machine Status
    message1 = """🖥️ <b>MACHINE MONITORING SYSTEM</b>

✅ <b>Trạng thái hệ thống:</b>
• SyncGuard Service: Running
• BotGuard Service: Running  
• Syncthing: Active
• Telegram Bot: Connected

🌍 <b>Máy con đang hoạt động:</b>
• Cty Bình Nguyễn Derco: 5 máy
• Cty Tiến Bình Yến: 5 máy
• Tổng cộng: 10 máy

📊 <b>Thống kê:</b>
• CPU Usage: 15-20%
• Memory: 70-75%
• Disk: 59%
• Network: Stable"""
    
    msg_id1 = send_telegram_message(message1)
    if msg_id1:
        print(f"✅ Test 1 - Machine Status: Message ID {msg_id1}")
    
    # Test 2: Company Report
    message2 = """🏢 <b>BÁO CÁO THEO CÔNG TY</b>

📋 <b>Cty Bình Nguyễn Derco:</b>
• MST: 5702126556
• Số máy: 5
• Trạng thái: Hoạt động 100%
• File XML: 5 files

📋 <b>Cty Tiến Bình Yến:</b>
• MST: 0123456789  
• Số máy: 5
• Trạng thái: Hoạt động 100%
• File XML: 5 files

🎯 <b>Tổng kết:</b>
• Tổng công ty: 2
• Tổng máy: 10
• Tổng file XML: 10
• Hệ thống: Stable"""
    
    msg_id2 = send_telegram_message(message2)
    if msg_id2:
        print(f"✅ Test 2 - Company Report: Message ID {msg_id2}")
    
    # Test 3: Performance Metrics
    message3 = """⚡ <b>PERFORMANCE METRICS</b>

🚀 <b>Hiệu năng hệ thống:</b>
• File validation: ≤1s
• Service restart: ≤10s
• Telegram response: ≤2s
• Memory usage: 70MB

📈 <b>Thống kê hoạt động:</b>
• Uptime: 99.9%
• File processed: 10
• Fake files blocked: 0
• Services restarted: 0

🎯 <b>Đánh giá:</b>
• Hệ thống: Excellent
• Performance: Optimal
• Stability: High"""
    
    msg_id3 = send_telegram_message(message3)
    if msg_id3:
        print(f"✅ Test 3 - Performance: Message ID {msg_id3}")
    
    print("\n🏁 Test Machine Monitoring hoàn thành!")
    print("📱 Kiểm tra Telegram group để xem kết quả")

if __name__ == "__main__":
    if TELEGRAM_BOT_TOKEN == "":
        print("❌ Chưa cấu hình TELEGRAM_BOT_TOKEN!")
    elif TELEGRAM_GROUP_ID == "":
        print("❌ Chưa cấu hình TELEGRAM_GROUP_ID!")
    else:
        print(f"✅ Token: {TELEGRAM_BOT_TOKEN[:20]}...")
        print(f"✅ Group ID: {TELEGRAM_GROUP_ID}")
        print("\n🔄 Đang test Machine Monitoring...")
        test_machine_monitoring()
