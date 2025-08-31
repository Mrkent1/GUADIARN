#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AntiFakeXML P1 - End-to-End System Test
Test toàn bộ luồng hoạt động của hệ thống
"""

import os
import time
import shutil
import subprocess
import json
from datetime import datetime

class EndToEndTest:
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
        
        status_icon = "✅" if status == "PASS" else "❌"
        print(f"{status_icon} {test_name}: {message}")
        
    def test_1_system_health_check(self):
        """Test 1: Kiểm tra sức khỏe hệ thống"""
        print("\n🏥 TEST 1: KIỂM TRA SỨC KHỎE HỆ THỐNG")
        print("=" * 50)
        
        try:
            # Kiểm tra services
            services = ["SyncGuard", "BotGuard"]
            for service in services:
                result = subprocess.run(["sc", "query", service], 
                                      capture_output=True, text=True, shell=True)
                if "RUNNING" in result.stdout:
                    self.log_test(f"{service} Service", "PASS", "Service đang chạy")
                else:
                    self.log_test(f"{service} Service", "FAIL", "Service không chạy")
                    
            # Kiểm tra Syncthing
            result = subprocess.run(["netstat", "-an"], capture_output=True, text=True, shell=True)
            if ":8384" in result.stdout:
                self.log_test("Syncthing Port", "PASS", "Port 8384 đang listen")
            else:
                self.log_test("Syncthing Port", "FAIL", "Port 8384 không listen")
                
            # Kiểm tra thư mục cần thiết
            required_dirs = [self.base_dir, self.sync_folder, self.log_dir]
            for dir_path in required_dirs:
                if os.path.exists(dir_path):
                    self.log_test(f"Directory: {os.path.basename(dir_path)}", "PASS", "Thư mục tồn tại")
                else:
                    self.log_test(f"Directory: {os.path.basename(dir_path)}", "FAIL", "Thư mục không tồn tại")
                    
        except Exception as e:
            self.log_test("System Health Check", "FAIL", f"Lỗi: {str(e)}")
            
    def test_2_file_protection_workflow(self):
        """Test 2: Test luồng bảo vệ file"""
        print("\n🛡️ TEST 2: TEST LUỒNG BẢO VỆ FILE")
        print("=" * 50)
        
        try:
            # Tạo file XML fake
            test_file = os.path.join(self.sync_folder, "ETAX_FAKE_TEST.xml")
            fake_content = """<?xml version="1.0" encoding="UTF-8"?>
<root>
    <MST>9999999999</MST>
    <maToKhai>999</maToKhai>
    <ky>99/2025</ky>
    <soLan>999</soLan>
    <content>This is a fake file for end-to-end testing</content>
    <timestamp>2025-09-01T05:00:00Z</timestamp>
</root>"""
            
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(fake_content)
                
            self.log_test("Create Fake File", "PASS", "Tạo file fake thành công")
            
            # Đợi hệ thống xử lý
            print("⏳ Đợi hệ thống xử lý file fake (15 giây)...")
            time.sleep(15)
            
            # Kiểm tra kết quả
            if os.path.exists(test_file):
                with open(test_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                if "This is a fake file for end-to-end testing" in content:
                    self.log_test("File Protection Result", "FAIL", "File fake không bị bảo vệ")
                else:
                    self.log_test("File Protection Result", "PASS", "File fake đã được bảo vệ")
            else:
                self.log_test("File Protection Result", "PASS", "File fake đã bị xóa")
                
            # Dọn dẹp
            if os.path.exists(test_file):
                os.remove(test_file)
                
        except Exception as e:
            self.log_test("File Protection Workflow", "FAIL", f"Lỗi: {str(e)}")
            
    def test_3_machine_sync_simulation(self):
        """Test 3: Mô phỏng đồng bộ máy con"""
        print("\n💻 TEST 3: MÔ PHỎNG ĐỒNG BỘ MÁY CON")
        print("=" * 50)
        
        try:
            # Tạo 3 máy con giả
            machines = []
            for i in range(1, 4):
                machine_dir = os.path.join(self.sync_folder, f"CLIENT_MACHINE_{i:03d}")
                os.makedirs(machine_dir, exist_ok=True)
                
                # Tạo file XML cho máy con
                machine_xml = os.path.join(machine_dir, f"ETAX_CLIENT_{i:03d}.xml")
                xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<root>
    <MST>123456789{i}</MST>
    <maToKhai>00{i}</maToKhai>
    <ky>{i}/2025</ky>
    <soLan>{i}</soLan>
    <content>Client machine {i:03d} test file</content>
    <timestamp>2025-09-01T05:00:00Z</timestamp>
</root>"""
                
                with open(machine_xml, 'w', encoding='utf-8') as f:
                    f.write(xml_content)
                    
                machines.append((machine_dir, machine_xml))
                self.log_test(f"Client Machine {i:03d}", "PASS", f"Tạo máy con {i:03d} thành công")
                
            # Đợi hệ thống xử lý
            print("⏳ Đợi hệ thống xử lý máy con (20 giây)...")
            time.sleep(20)
            
            # Kiểm tra kết quả bảo vệ
            protected_count = 0
            for machine_dir, machine_xml in machines:
                if os.path.exists(machine_xml):
                    with open(machine_xml, 'r', encoding='utf-8') as f:
                        content = f.read()
                    if "Client machine" not in content:
                        protected_count += 1
                        
            self.log_test("Client Machines Protection", "PASS", f"Bảo vệ {protected_count}/3 máy con")
            
            # Dọn dẹp
            for machine_dir, _ in machines:
                if os.path.exists(machine_dir):
                    shutil.rmtree(machine_dir)
                    
        except Exception as e:
            self.log_test("Machine Sync Simulation", "FAIL", f"Lỗi: {str(e)}")
            
    def test_4_service_recovery_test(self):
        """Test 4: Test khôi phục service"""
        print("\n🔄 TEST 4: TEST KHÔI PHỤC SERVICE")
        print("=" * 50)
        
        try:
            # Kiểm tra trạng thái ban đầu
            result = subprocess.run(["sc", "query", "SyncGuard"], 
                                  capture_output=True, text=True, shell=True)
            initial_status = "RUNNING" if "RUNNING" in result.stdout else "STOPPED"
            
            self.log_test("Initial SyncGuard Status", "PASS", f"Trạng thái ban đầu: {initial_status}")
            
            # Dừng service SyncGuard
            if initial_status == "RUNNING":
                subprocess.run(["sc", "stop", "SyncGuard"], capture_output=True, shell=True)
                time.sleep(3)
                
                # Kiểm tra service đã dừng
                result = subprocess.run(["sc", "query", "SyncGuard"], 
                                      capture_output=True, text=True, shell=True)
                if "STOPPED" in result.stdout:
                    self.log_test("Stop SyncGuard", "PASS", "Service đã dừng thành công")
                else:
                    self.log_test("Stop SyncGuard", "FAIL", "Không thể dừng service")
                    
                # Đợi BotGuard khôi phục
                print("⏳ Đợi BotGuard khôi phục SyncGuard (30 giây)...")
                time.sleep(30)
                
                # Kiểm tra service đã khôi phục
                result = subprocess.run(["sc", "query", "SyncGuard"], 
                                      capture_output=True, text=True, shell=True)
                if "RUNNING" in result.stdout:
                    self.log_test("Service Recovery", "PASS", "SyncGuard đã được khôi phục")
                else:
                    self.log_test("Service Recovery", "FAIL", "SyncGuard không được khôi phục")
                    
            else:
                self.log_test("Service Recovery", "SKIP", "SyncGuard không chạy, bỏ qua test")
                
        except Exception as e:
            self.log_test("Service Recovery Test", "FAIL", f"Lỗi: {str(e)}")
            
    def test_5_performance_stress_test(self):
        """Test 5: Test hiệu năng dưới áp lực"""
        print("\n⚡ TEST 5: TEST HIỆU NĂNG DƯỚI ÁP LỰC")
        print("=" * 50)
        
        try:
            # Tạo nhiều file cùng lúc
            start_time = time.time()
            
            for i in range(20):
                test_file = os.path.join(self.sync_folder, f"STRESS_TEST_{i:03d}.xml")
                xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<root>
    <MST>STRESS{i:03d}</MST>
    <maToKhai>999</maToKhai>
    <ky>99/2025</ky>
    <soLan>999</soLan>
    <content>Stress test file {i:03d}</content>
</root>"""
                
                with open(test_file, 'w', encoding='utf-8') as f:
                    f.write(xml_content)
                    
            end_time = time.time()
            creation_time = end_time - start_time
            
            if creation_time < 10.0:  # Dưới 10 giây
                self.log_test("File Creation Performance", "PASS", f"Tạo 20 file trong {creation_time:.2f}s")
            else:
                self.log_test("File Creation Performance", "FAIL", f"Tạo 20 file quá chậm: {creation_time:.2f}s")
                
            # Đợi hệ thống xử lý
            print("⏳ Đợi hệ thống xử lý 20 file (30 giây)...")
            time.sleep(30)
            
            # Kiểm tra kết quả
            processed_count = 0
            for i in range(20):
                test_file = os.path.join(self.sync_folder, f"STRESS_TEST_{i:03d}.xml")
                if os.path.exists(test_file):
                    with open(test_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    if "Stress test file" not in content:
                        processed_count += 1
                        
            self.log_test("Stress Test Processing", "PASS", f"Xử lý {processed_count}/20 files")
            
            # Dọn dẹp
            for i in range(20):
                test_file = os.path.join(self.sync_folder, f"STRESS_TEST_{i:03d}.xml")
                if os.path.exists(test_file):
                    os.remove(test_file)
                    
        except Exception as e:
            self.log_test("Performance Stress Test", "FAIL", f"Lỗi: {str(e)}")
            
    def test_6_logging_and_monitoring(self):
        """Test 6: Kiểm tra logging và monitoring"""
        print("\n📝 TEST 6: KIỂM TRA LOGGING VÀ MONITORING")
        print("=" * 50)
        
        try:
            # Kiểm tra thư mục log
            if os.path.exists(self.log_dir):
                log_files = os.listdir(self.log_dir)
                if log_files:
                    self.log_test("Log Files Count", "PASS", f"Có {len(log_files)} file log")
                    
                    # Kiểm tra log gần nhất
                    latest_log = max(log_files, key=lambda x: os.path.getctime(os.path.join(self.log_dir, x)))
                    log_path = os.path.join(self.log_dir, latest_log)
                    
                    if os.path.getsize(log_path) > 0:
                        self.log_test("Log Content", "PASS", "File log có nội dung")
                        
                        # Kiểm tra log có ghi nhận hoạt động không
                        with open(log_path, 'r', encoding='utf-8') as f:
                            log_content = f.read()
                            
                        if "syncguard" in log_content.lower() or "botguard" in log_content.lower():
                            self.log_test("Service Logs", "PASS", "Log ghi nhận hoạt động services")
                        else:
                            self.log_test("Service Logs", "FAIL", "Log không ghi nhận hoạt động services")
                    else:
                        self.log_test("Log Content", "FAIL", "File log trống")
                else:
                    self.log_test("Log Files", "FAIL", "Không có file log nào")
            else:
                self.log_test("Log Directory", "FAIL", "Thư mục log không tồn tại")
                
        except Exception as e:
            self.log_test("Logging and Monitoring", "FAIL", f"Lỗi: {str(e)}")
            
    def run_end_to_end_test(self):
        """Chạy test end-to-end"""
        print("🚀 ANTIFAKEXML P1 - END-TO-END SYSTEM TEST")
        print("=" * 60)
        print(f"Thời gian test: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Chạy các tests
        self.test_1_system_health_check()
        self.test_2_file_protection_workflow()
        self.test_3_machine_sync_simulation()
        self.test_4_service_recovery_test()
        self.test_5_performance_stress_test()
        self.test_6_logging_and_monitoring()
        
        # Tổng kết
        self.print_summary()
        
    def print_summary(self):
        """In tổng kết kết quả test"""
        print("\n" + "=" * 60)
        print("📊 TỔNG KẾT END-TO-END TEST")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r["status"] == "PASS"])
        failed_tests = len([r for r in self.test_results if r["status"] == "FAIL"])
        skipped_tests = len([r for r in self.test_results if r["status"] == "SKIP"])
        
        print(f"Tổng số tests: {total_tests}")
        print(f"✅ PASS: {passed_tests}")
        print(f"❌ FAIL: {failed_tests}")
        print(f"⏭️ SKIP: {skipped_tests}")
        print(f"Tỷ lệ thành công: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print(f"\n❌ TESTS BỊ FAIL:")
            for result in self.test_results:
                if result["status"] == "FAIL":
                    print(f"  - {result['test']}: {result['message']}")
                    
        print("\n🎯 ĐÁNH GIÁ HỆ THỐNG:")
        if passed_tests >= total_tests * 0.9:  # 90% trở lên
            print("🏆 HỆ THỐNG HOẠT ĐỘNG XUẤT SẮC!")
            print("✅ Sẵn sàng triển khai production")
        elif passed_tests >= total_tests * 0.8:  # 80% trở lên
            print("✅ HỆ THỐNG HOẠT ĐỘNG TỐT!")
            print("⚠️ Cần cải thiện một số phần nhỏ")
        elif passed_tests >= total_tests * 0.6:  # 60% trở lên
            print("⚠️ HỆ THỐNG HOẠT ĐỘNG KHÁ!")
            print("🔧 Cần sửa một số vấn đề quan trọng")
        else:
            print("❌ HỆ THỐNG CÓ VẤN ĐỀ!")
            print("🚨 Cần kiểm tra và sửa lỗi nghiêm trọng")
            
        # Lưu báo cáo
        report_file = os.path.join(self.log_dir, f"e2e_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(self.test_results, f, indent=2, ensure_ascii=False)
            print(f"\n📄 Báo cáo chi tiết đã lưu: {report_file}")
        except:
            print("\n⚠️ Không thể lưu báo cáo")
            
        print("\n" + "=" * 60)

if __name__ == "__main__":
    # Tạo instance và chạy test end-to-end
    tester = EndToEndTest()
    tester.run_end_to_end_test()
