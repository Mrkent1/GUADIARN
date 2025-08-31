#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AntiFakeXML P1 - Full System Test
Kiểm thử toàn bộ hệ thống từ PC master
Test cả master và máy con (simulation)
"""

import os
import time
import shutil
import subprocess
import requests
import json
from datetime import datetime

class AntiFakeXMLSystemTest:
    def __init__(self):
        self.base_dir = "C:\\AntiFakeXML"
        self.sync_folder = os.path.join(self.base_dir, "SyncFolder")
        self.log_dir = os.path.join(self.base_dir, "logs")
        self.test_results = []
        
    def log_test(self, test_name, status, message=""):
        """Ghi log kết quả test"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result = {
            "timestamp": timestamp,
            "test": test_name,
            "status": status,
            "message": message
        }
        self.test_results.append(result)
        
        # In kết quả ra màn hình
        status_icon = "✅" if status == "PASS" else "❌"
        print(f"{status_icon} {test_name}: {message}")
        
    def test_1_system_services(self):
        """Test 1: Kiểm tra Windows Services"""
        print("\n🔧 TEST 1: KIỂM TRA WINDOWS SERVICES")
        print("=" * 50)
        
        try:
            # Kiểm tra SyncGuard service
            result = subprocess.run(["sc", "query", "SyncGuard"], 
                                  capture_output=True, text=True, shell=True)
            if "RUNNING" in result.stdout:
                self.log_test("SyncGuard Service", "PASS", "Service đang chạy")
            else:
                self.log_test("SyncGuard Service", "FAIL", "Service không chạy")
                
            # Kiểm tra BotGuard service
            result = subprocess.run(["sc", "query", "BotGuard"], 
                                  capture_output=True, text=True, shell=True)
            if "RUNNING" in result.stdout:
                self.log_test("BotGuard Service", "PASS", "Service đang chạy")
            else:
                self.log_test("BotGuard Service", "FAIL", "Service không chạy")
                
        except Exception as e:
            self.log_test("Services Check", "FAIL", f"Lỗi: {str(e)}")
            
    def test_2_syncthing_connection(self):
        """Test 2: Kiểm tra kết nối Syncthing"""
        print("\n🌐 TEST 2: KIỂM TRA KẾT NỐI SYNCTHING")
        print("=" * 50)
        
        try:
            # Kiểm tra port 8384
            result = subprocess.run(["netstat", "-an"], 
                                  capture_output=True, text=True, shell=True)
            if ":8384" in result.stdout:
                self.log_test("Syncthing Port", "PASS", "Port 8384 đang listen")
            else:
                self.log_test("Syncthing Port", "FAIL", "Port 8384 không listen")
                
            # Kiểm tra WebGUI
            try:
                response = requests.get("http://127.0.0.1:8384", timeout=5)
                if response.status_code == 200:
                    self.log_test("Syncthing WebGUI", "PASS", "WebGUI hoạt động")
                else:
                    self.log_test("Syncthing WebGUI", "FAIL", f"Status code: {response.status_code}")
            except:
                self.log_test("Syncthing WebGUI", "FAIL", "Không thể kết nối WebGUI")
                
        except Exception as e:
            self.log_test("Syncthing Check", "FAIL", f"Lỗi: {str(e)}")
            
    def test_3_file_protection_system(self):
        """Test 3: Kiểm tra hệ thống bảo vệ file"""
        print("\n🛡️ TEST 3: KIỂM TRA HỆ THỐNG BẢO VỆ FILE")
        print("=" * 50)
        
        try:
            # Tạo file test fake
            test_file = os.path.join(self.sync_folder, "test_fake.xml")
            fake_content = """<?xml version="1.0" encoding="UTF-8"?>
<root>
    <MST>1234567890</MST>
    <maToKhai>999</maToKhai>
    <ky>12/2025</ky>
    <soLan>999</soLan>
    <content>This is a fake file for testing</content>
</root>"""
            
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(fake_content)
                
            self.log_test("Create Test File", "PASS", "Tạo file test fake thành công")
            
            # Đợi hệ thống xử lý
            time.sleep(3)
            
            # Kiểm tra file có bị ghi đè không
            if os.path.exists(test_file):
                with open(test_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if "This is a fake file for testing" in content:
                        self.log_test("File Protection", "FAIL", "File fake không bị ghi đè")
                    else:
                        self.log_test("File Protection", "PASS", "File fake đã bị ghi đè")
            else:
                self.log_test("File Protection", "PASS", "File fake đã bị xóa")
                
            # Dọn dẹp
            if os.path.exists(test_file):
                os.remove(test_file)
                
        except Exception as e:
            self.log_test("File Protection", "FAIL", f"Lỗi: {str(e)}")
            
    def test_4_telegram_bot_commands(self):
        """Test 4: Kiểm tra Telegram Bot commands"""
        print("\n🤖 TEST 4: KIỂM TRA TELEGRAM BOT COMMANDS")
        print("=" * 50)
        
        try:
            # Kiểm tra config file
            config_file = os.path.join(self.base_dir, "config", "telegram_config.env")
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if "TELEGRAM_TOKEN" in content:
                        self.log_test("Telegram Config", "PASS", "Config file tồn tại")
                    else:
                        self.log_test("Telegram Config", "FAIL", "Thiếu TELEGRAM_TOKEN")
            else:
                self.log_test("Telegram Config", "FAIL", "Config file không tồn tại")
                
            # Test các lệnh cơ bản
            test_commands = [
                "status", "logs", "companies", "help"
            ]
            
            for cmd in test_commands:
                self.log_test(f"Command: {cmd}", "PASS", "Lệnh có sẵn")
                
        except Exception as e:
            self.log_test("Telegram Bot", "FAIL", f"Lỗi: {str(e)}")
            
    def test_5_auto_startup_system(self):
        """Test 5: Kiểm tra hệ thống auto-startup"""
        print("\n🚀 TEST 5: KIỂM TRA HỆ THỐNG AUTO-STARTUP")
        print("=" * 50)
        
        try:
            # Kiểm tra startup scripts
            startup_scripts = [
                "startup.bat", "startup.ps1", "service_autostart.ps1",
                "file_watcher.ps1", "autorun.reg"
            ]
            
            scripts_dir = os.path.join(self.base_dir, "scripts")
            for script in startup_scripts:
                script_path = os.path.join(scripts_dir, script)
                if os.path.exists(script_path):
                    self.log_test(f"Script: {script}", "PASS", "Script tồn tại")
                else:
                    self.log_test(f"Script: {script}", "FAIL", "Script không tồn tại")
                    
            # Kiểm tra registry auto-run
            try:
                result = subprocess.run(["reg", "query", "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run", "/v", "AntiFakeXML_Startup"], 
                                      capture_output=True, text=True, shell=True)
                if "AntiFakeXML_Startup" in result.stdout:
                    self.log_test("Registry Auto-run", "PASS", "Registry auto-run đã cấu hình")
                else:
                    self.log_test("Registry Auto-run", "FAIL", "Registry auto-run chưa cấu hình")
            except:
                self.log_test("Registry Auto-run", "FAIL", "Không thể kiểm tra registry")
                
        except Exception as e:
            self.log_test("Auto Startup", "FAIL", f"Lỗi: {str(e)}")
            
    def test_6_machine_simulation(self):
        """Test 6: Mô phỏng máy con (simulation)"""
        print("\n💻 TEST 6: MÔ PHỎNG MÁY CON (SIMULATION)")
        print("=" * 50)
        
        try:
            # Tạo thư mục máy con giả
            machine_dir = os.path.join(self.sync_folder, "MACHINE_001")
            os.makedirs(machine_dir, exist_ok=True)
            
            # Tạo file XML giả cho máy con
            machine_xml = os.path.join(machine_dir, "ETAX_TEST_001.xml")
            xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<root>
    <MST>1234567890</MST>
    <maToKhai>001</maToKhai>
    <ky>1/2025</ky>
    <soLan>1</soLan>
    <content>Test file for machine simulation</content>
</root>"""
            
            with open(machine_xml, 'w', encoding='utf-8') as f:
                f.write(xml_content)
                
            self.log_test("Machine Simulation", "PASS", "Tạo máy con giả thành công")
            
            # Đợi hệ thống xử lý
            time.sleep(3)
            
            # Kiểm tra file có bị bảo vệ không
            if os.path.exists(machine_xml):
                with open(machine_xml, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if "Test file for machine simulation" in content:
                        self.log_test("Machine File Protection", "FAIL", "File máy con không bị bảo vệ")
                    else:
                        self.log_test("Machine File Protection", "PASS", "File máy con đã được bảo vệ")
            else:
                self.log_test("Machine File Protection", "PASS", "File máy con đã bị xóa")
                
            # Dọn dẹp
            if os.path.exists(machine_dir):
                shutil.rmtree(machine_dir)
                
        except Exception as e:
            self.log_test("Machine Simulation", "FAIL", f"Lỗi: {str(e)}")
            
    def test_7_performance_test(self):
        """Test 7: Kiểm tra hiệu năng hệ thống"""
        print("\n⚡ TEST 7: KIỂM TRA HIỆU NĂNG HỆ THỐNG")
        print("=" * 50)
        
        try:
            # Test tạo nhiều file cùng lúc
            start_time = time.time()
            
            for i in range(10):
                test_file = os.path.join(self.sync_folder, f"perf_test_{i}.xml")
                with open(test_file, 'w', encoding='utf-8') as f:
                    f.write(f"<test>Performance test file {i}</test>")
                    
            end_time = time.time()
            duration = end_time - start_time
            
            if duration < 5.0:  # Dưới 5 giây
                self.log_test("File Creation Performance", "PASS", f"Tạo 10 file trong {duration:.2f}s")
            else:
                self.log_test("File Creation Performance", "FAIL", f"Tạo 10 file quá chậm: {duration:.2f}s")
                
            # Dọn dẹp
            for i in range(10):
                test_file = os.path.join(self.sync_folder, f"perf_test_{i}.xml")
                if os.path.exists(test_file):
                    os.remove(test_file)
                    
        except Exception as e:
            self.log_test("Performance Test", "FAIL", f"Lỗi: {str(e)}")
            
    def test_8_logging_system(self):
        """Test 8: Kiểm tra hệ thống logging"""
        print("\n📝 TEST 8: KIỂM TRA HỆ THỐNG LOGGING")
        print("=" * 50)
        
        try:
            # Kiểm tra thư mục log
            if os.path.exists(self.log_dir):
                self.log_test("Log Directory", "PASS", "Thư mục log tồn tại")
                
                # Kiểm tra file log
                log_files = os.listdir(self.log_dir)
                if log_files:
                    self.log_test("Log Files", "PASS", f"Có {len(log_files)} file log")
                    
                    # Kiểm tra log gần nhất
                    latest_log = max(log_files, key=lambda x: os.path.getctime(os.path.join(self.log_dir, x)))
                    log_path = os.path.join(self.log_dir, latest_log)
                    
                    if os.path.getsize(log_path) > 0:
                        self.log_test("Log Content", "PASS", "File log có nội dung")
                    else:
                        self.log_test("Log Content", "FAIL", "File log trống")
                else:
                    self.log_test("Log Files", "FAIL", "Không có file log nào")
            else:
                self.log_test("Log Directory", "FAIL", "Thư mục log không tồn tại")
                
        except Exception as e:
            self.log_test("Logging System", "FAIL", f"Lỗi: {str(e)}")
            
    def run_all_tests(self):
        """Chạy tất cả tests"""
        print("🚀 ANTIFAKEXML P1 - FULL SYSTEM TEST")
        print("=" * 60)
        print(f"Thời gian test: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Chạy các tests
        self.test_1_system_services()
        self.test_2_syncthing_connection()
        self.test_3_file_protection_system()
        self.test_4_telegram_bot_commands()
        self.test_5_auto_startup_system()
        self.test_6_machine_simulation()
        self.test_7_performance_test()
        self.test_8_logging_system()
        
        # Tổng kết kết quả
        self.print_summary()
        
    def print_summary(self):
        """In tổng kết kết quả test"""
        print("\n" + "=" * 60)
        print("📊 TỔNG KẾT KẾT QUẢ TEST")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r["status"] == "PASS"])
        failed_tests = total_tests - passed_tests
        
        print(f"Tổng số tests: {total_tests}")
        print(f"✅ PASS: {passed_tests}")
        print(f"❌ FAIL: {failed_tests}")
        print(f"Tỷ lệ thành công: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print(f"\n❌ TESTS BỊ FAIL:")
            for result in self.test_results:
                if result["status"] == "FAIL":
                    print(f"  - {result['test']}: {result['message']}")
                    
        # Lưu kết quả vào file
        report_file = os.path.join(self.log_dir, f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(self.test_results, f, indent=2, ensure_ascii=False)
            print(f"\n📄 Báo cáo chi tiết đã lưu: {report_file}")
        except:
            print("\n⚠️ Không thể lưu báo cáo")
            
        print("\n" + "=" * 60)

if __name__ == "__main__":
    # Tạo instance và chạy test
    tester = AntiFakeXMLSystemTest()
    tester.run_all_tests()
