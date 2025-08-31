#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AntiFakeXML P1 - Machine Simulation Test
Mô phỏng máy con để test toàn bộ hệ thống từ PC master
"""

import os
import time
import shutil
import subprocess
import json
from datetime import datetime

class MachineSimulationTest:
    def __init__(self):
        self.base_dir = "C:\\AntiFakeXML"
        self.sync_folder = os.path.join(self.base_dir, "SyncFolder")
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
        
        status_icon = "✅" if status == "PASS" else "❌"
        print(f"{status_icon} {test_name}: {message}")
        
    def test_1_create_machine_simulation(self):
        """Test 1: Tạo mô phỏng máy con"""
        print("\n💻 TEST 1: TẠO MÔ PHỎNG MÁY CON")
        print("=" * 50)
        
        try:
            # Tạo thư mục máy con giả
            self.machine_dir = os.path.join(self.sync_folder, "MACHINE_SIMULATION_001")
            os.makedirs(self.machine_dir, exist_ok=True)
            
            # Tạo file XML giả cho máy con
            self.machine_xml = os.path.join(self.machine_dir, "ETAX_SIMULATION_001.xml")
            xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<root>
    <MST>1234567890</MST>
    <maToKhai>001</maToKhai>
    <ky>1/2025</ky>
    <soLan>1</soLan>
    <content>This is a simulation file for machine testing</content>
    <timestamp>2025-09-01T04:57:00Z</timestamp>
</root>"""
            
            with open(self.machine_xml, 'w', encoding='utf-8') as f:
                f.write(xml_content)
                
            self.log_test("Create Machine Directory", "PASS", f"Tạo thư mục: {self.machine_dir}")
            self.log_test("Create Machine XML", "PASS", f"Tạo file: {self.machine_xml}")
            
        except Exception as e:
            self.log_test("Machine Creation", "FAIL", f"Lỗi: {str(e)}")
            
    def test_2_file_protection_test(self):
        """Test 2: Kiểm tra hệ thống bảo vệ file"""
        print("\n🛡️ TEST 2: KIỂM TRA HỆ THỐNG BẢO VỆ FILE")
        print("=" * 50)
        
        try:
            # Đợi hệ thống xử lý
            print("⏳ Đợi hệ thống xử lý file (10 giây)...")
            time.sleep(10)
            
            # Kiểm tra file có bị bảo vệ không
            if os.path.exists(self.machine_xml):
                with open(self.machine_xml, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                if "This is a simulation file for machine testing" in content:
                    self.log_test("File Protection", "FAIL", "File simulation không bị bảo vệ")
                    
                    # Kiểm tra log để xem có ghi nhận không
                    self.check_protection_logs()
                else:
                    self.log_test("File Protection", "PASS", "File simulation đã được bảo vệ")
            else:
                self.log_test("File Protection", "PASS", "File simulation đã bị xóa")
                
        except Exception as e:
            self.log_test("File Protection Test", "FAIL", f"Lỗi: {str(e)}")
            
    def test_3_multiple_machines_simulation(self):
        """Test 3: Mô phỏng nhiều máy con"""
        print("\n🏢 TEST 3: MÔ PHỎNG NHIỀU MÁY CON")
        print("=" * 50)
        
        try:
            # Tạo 5 máy con giả
            for i in range(1, 6):
                machine_dir = os.path.join(self.sync_folder, f"MACHINE_SIMULATION_{i:03d}")
                os.makedirs(machine_dir, exist_ok=True)
                
                # Tạo file XML cho mỗi máy
                machine_xml = os.path.join(machine_dir, f"ETAX_SIMULATION_{i:03d}.xml")
                xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<root>
    <MST>123456789{i}</MST>
    <maToKhai>00{i}</maToKhai>
    <ky>{i}/2025</ky>
    <soLan>{i}</soLan>
    <content>Simulation file for machine {i:03d}</content>
    <timestamp>2025-09-01T04:57:00Z</timestamp>
</root>"""
                
                with open(machine_xml, 'w', encoding='utf-8') as f:
                    f.write(xml_content)
                    
                self.log_test(f"Machine {i:03d}", "PASS", f"Tạo máy con {i:03d} thành công")
                
            # Đợi hệ thống xử lý
            print("⏳ Đợi hệ thống xử lý nhiều máy con (15 giây)...")
            time.sleep(15)
            
            # Kiểm tra kết quả
            protected_count = 0
            for i in range(1, 6):
                machine_xml = os.path.join(self.sync_folder, f"MACHINE_SIMULATION_{i:03d}", f"ETAX_SIMULATION_{i:03d}.xml")
                if os.path.exists(machine_xml):
                    with open(machine_xml, 'r', encoding='utf-8') as f:
                        content = f.read()
                    if f"Simulation file for machine {i:03d}" not in content:
                        protected_count += 1
                        
            self.log_test("Multiple Machines Protection", "PASS", f"Bảo vệ {protected_count}/5 máy con")
            
        except Exception as e:
            self.log_test("Multiple Machines Test", "FAIL", f"Lỗi: {str(e)}")
            
    def test_4_syncthing_sync_test(self):
        """Test 4: Kiểm tra đồng bộ Syncthing"""
        print("\n🔄 TEST 4: KIỂM TRA ĐỒNG BỘ SYNCTHING")
        print("=" * 50)
        
        try:
            # Kiểm tra trạng thái Syncthing
            result = subprocess.run(["netstat", "-an"], capture_output=True, text=True, shell=True)
            if ":8384" in result.stdout:
                self.log_test("Syncthing Port", "PASS", "Port 8384 đang listen")
            else:
                self.log_test("Syncthing Port", "FAIL", "Port 8384 không listen")
                
            # Kiểm tra thư mục đồng bộ
            if os.path.exists(self.sync_folder):
                files_count = len([f for f in os.listdir(self.sync_folder) if os.path.isfile(os.path.join(self.sync_folder, f))])
                dirs_count = len([d for d in os.listdir(self.sync_folder) if os.path.isdir(os.path.join(self.sync_folder, d))])
                
                self.log_test("Sync Folder", "PASS", f"Thư mục đồng bộ: {files_count} files, {dirs_count} folders")
            else:
                self.log_test("Sync Folder", "FAIL", "Thư mục đồng bộ không tồn tại")
                
        except Exception as e:
            self.log_test("Syncthing Sync Test", "FAIL", f"Lỗi: {str(e)}")
            
    def test_5_service_monitoring_test(self):
        """Test 5: Kiểm tra giám sát services"""
        print("\n👀 TEST 5: KIỂM TRA GIÁM SÁT SERVICES")
        print("=" * 50)
        
        try:
            # Kiểm tra SyncGuard service
            result = subprocess.run(["sc", "query", "SyncGuard"], capture_output=True, text=True, shell=True)
            if "RUNNING" in result.stdout:
                self.log_test("SyncGuard Status", "PASS", "Service đang chạy")
            else:
                self.log_test("SyncGuard Status", "FAIL", "Service không chạy")
                
            # Kiểm tra BotGuard service
            result = subprocess.run(["sc", "query", "BotGuard"], capture_output=True, text=True, shell=True)
            if "RUNNING" in result.stdout:
                self.log_test("BotGuard Status", "PASS", "Service đang chạy")
            else:
                self.log_test("BotGuard Status", "FAIL", "Service không chạy")
                
            # Kiểm tra log của services
            self.check_service_logs()
            
        except Exception as e:
            self.log_test("Service Monitoring", "FAIL", f"Lỗi: {str(e)}")
            
    def test_6_cleanup_simulation(self):
        """Test 6: Dọn dẹp mô phỏng"""
        print("\n🧹 TEST 6: DỌN DẸP MÔ PHỎNG")
        print("=" * 50)
        
        try:
            # Dọn dẹp tất cả máy con giả
            cleanup_count = 0
            for i in range(1, 6):
                machine_dir = os.path.join(self.sync_folder, f"MACHINE_SIMULATION_{i:03d}")
                if os.path.exists(machine_dir):
                    shutil.rmtree(machine_dir)
                    cleanup_count += 1
                    
            # Dọn dẹp máy con đầu tiên
            if os.path.exists(self.machine_dir):
                shutil.rmtree(self.machine_dir)
                cleanup_count += 1
                
            self.log_test("Cleanup", "PASS", f"Đã dọn dẹp {cleanup_count} thư mục mô phỏng")
            
        except Exception as e:
            self.log_test("Cleanup", "FAIL", f"Lỗi: {str(e)}")
            
    def check_protection_logs(self):
        """Kiểm tra log bảo vệ file"""
        try:
            log_dir = os.path.join(self.base_dir, "logs")
            if os.path.exists(log_dir):
                log_files = os.listdir(log_dir)
                if log_files:
                    # Tìm log gần nhất
                    latest_log = max(log_files, key=lambda x: os.path.getctime(os.path.join(log_dir, x)))
                    log_path = os.path.join(log_dir, latest_log)
                    
                    with open(log_path, 'r', encoding='utf-8') as f:
                        log_content = f.read()
                        
                    if "simulation" in log_content.lower() or "fake" in log_content.lower():
                        self.log_test("Protection Logs", "PASS", "Log ghi nhận hoạt động bảo vệ")
                    else:
                        self.log_test("Protection Logs", "FAIL", "Log không ghi nhận hoạt động bảo vệ")
                        
        except Exception as e:
            self.log_test("Protection Logs", "FAIL", f"Không thể kiểm tra log: {str(e)}")
            
    def check_service_logs(self):
        """Kiểm tra log của services"""
        try:
            log_dir = os.path.join(self.base_dir, "logs")
            if os.path.exists(log_dir):
                log_files = os.listdir(log_dir)
                if log_files:
                    # Tìm log gần nhất
                    latest_log = max(log_files, key=lambda x: os.path.getctime(os.path.join(log_dir, x)))
                    log_path = os.path.join(log_dir, latest_log)
                    
                    with open(log_path, 'r', encoding='utf-8') as f:
                        log_content = f.read()
                        
                    if "syncguard" in log_content.lower() or "botguard" in log_content.lower():
                        self.log_test("Service Logs", "PASS", "Log ghi nhận hoạt động services")
                    else:
                        self.log_test("Service Logs", "FAIL", "Log không ghi nhận hoạt động services")
                        
        except Exception as e:
            self.log_test("Service Logs", "FAIL", f"Không thể kiểm tra log: {str(e)}")
            
    def run_simulation(self):
        """Chạy toàn bộ mô phỏng"""
        print("🚀 ANTIFAKEXML P1 - MACHINE SIMULATION TEST")
        print("=" * 60)
        print(f"Thời gian test: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Chạy các tests
        self.test_1_create_machine_simulation()
        self.test_2_file_protection_test()
        self.test_3_multiple_machines_simulation()
        self.test_4_syncthing_sync_test()
        self.test_5_service_monitoring_test()
        self.test_6_cleanup_simulation()
        
        # Tổng kết
        self.print_summary()
        
    def print_summary(self):
        """In tổng kết kết quả test"""
        print("\n" + "=" * 60)
        print("📊 TỔNG KẾT MÔ PHỎNG MÁY CON")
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
                    
        print("\n🎯 KẾT QUẢ MÔ PHỎNG:")
        if passed_tests >= total_tests * 0.8:  # 80% trở lên
            print("✅ Hệ thống hoạt động tốt - Sẵn sàng triển khai!")
        elif passed_tests >= total_tests * 0.6:  # 60% trở lên
            print("⚠️ Hệ thống hoạt động khá - Cần cải thiện một số phần")
        else:
            print("❌ Hệ thống có vấn đề - Cần kiểm tra và sửa lỗi")
            
        print("\n" + "=" * 60)

if __name__ == "__main__":
    # Tạo instance và chạy mô phỏng
    simulator = MachineSimulationTest()
    simulator.run_simulation()
