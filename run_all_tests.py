#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AntiFakeXML P1 - Run All Tests
Chạy tất cả tests để kiểm tra toàn bộ hệ thống
"""

import os
import sys
import subprocess
from datetime import datetime

def print_header():
    """In header đẹp"""
    print("=" * 80)
    print("🚀 ANTIFAKEXML P1 - COMPLETE SYSTEM TESTING SUITE")
    print("=" * 80)
    print(f"Thời gian test: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    print()

def print_menu():
    """In menu lựa chọn"""
    print("📋 CHỌN LOẠI TEST:")
    print("1. 🔧 Full System Test - Kiểm tra toàn bộ hệ thống")
    print("2. 💻 Machine Simulation Test - Mô phỏng máy con")
    print("3. 🚀 End-to-End Test - Test luồng hoạt động")
    print("4. 🏃‍♂️ Run All Tests - Chạy tất cả tests")
    print("5. 📊 View Test Reports - Xem báo cáo test")
    print("6. 🧹 Cleanup Test Files - Dọn dẹp file test")
    print("0. ❌ Exit - Thoát")
    print()

def run_test(test_name, script_name):
    """Chạy test cụ thể"""
    print(f"🚀 Đang chạy {test_name}...")
    print("=" * 60)
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=False, text=True)
        
        if result.returncode == 0:
            print(f"✅ {test_name} hoàn thành thành công!")
        else:
            print(f"❌ {test_name} có lỗi!")
            
    except Exception as e:
        print(f"❌ Lỗi khi chạy {test_name}: {str(e)}")
        
    print("=" * 60)
    print()

def run_all_tests():
    """Chạy tất cả tests"""
    print("🏃‍♂️ CHẠY TẤT CẢ TESTS...")
    print("=" * 60)
    
    tests = [
        ("Full System Test", "test_full_system.py"),
        ("Machine Simulation Test", "test_machine_simulation.py"),
        ("End-to-End Test", "test_end_to_end.py")
    ]
    
    for test_name, script_name in tests:
        if os.path.exists(script_name):
            run_test(test_name, script_name)
        else:
            print(f"⚠️ Không tìm thấy {script_name}")
            
    print("🎉 TẤT CẢ TESTS ĐÃ HOÀN THÀNH!")
    print("=" * 60)
    print()

def view_test_reports():
    """Xem báo cáo test"""
    print("📊 BÁO CÁO TESTS:")
    print("=" * 60)
    
    log_dir = "C:\\AntiFakeXML\\logs"
    if os.path.exists(log_dir):
        report_files = [f for f in os.listdir(log_dir) if f.startswith("test_report") or f.startswith("e2e_test_report")]
        
        if report_files:
            print(f"Tìm thấy {len(report_files)} báo cáo test:")
            for i, report in enumerate(report_files, 1):
                report_path = os.path.join(log_dir, report)
                file_size = os.path.getsize(report_path)
                mod_time = datetime.fromtimestamp(os.path.getmtime(report_path))
                print(f"{i}. {report}")
                print(f"   Kích thước: {file_size} bytes")
                print(f"   Thời gian: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
                print()
        else:
            print("Không có báo cáo test nào")
    else:
        print("Thư mục log không tồn tại")
        
    print("=" * 60)
    print()

def cleanup_test_files():
    """Dọn dẹp file test"""
    print("🧹 DỌN DẸP FILE TEST:")
    print("=" * 60)
    
    sync_folder = "C:\\AntiFakeXML\\SyncFolder"
    if os.path.exists(sync_folder):
        # Tìm và xóa các thư mục test
        test_dirs = []
        for item in os.listdir(sync_folder):
            item_path = os.path.join(sync_folder, item)
            if os.path.isdir(item_path) and ("SIMULATION" in item.upper() or "TEST" in item.upper() or "CLIENT" in item.upper()):
                test_dirs.append(item_path)
                
        if test_dirs:
            print(f"Tìm thấy {len(test_dirs)} thư mục test:")
            for test_dir in test_dirs:
                print(f"  - {os.path.basename(test_dir)}")
                
            confirm = input("\nBạn có muốn xóa tất cả thư mục test này không? (y/N): ")
            if confirm.lower() == 'y':
                for test_dir in test_dirs:
                    try:
                        import shutil
                        shutil.rmtree(test_dir)
                        print(f"✅ Đã xóa: {os.path.basename(test_dir)}")
                    except Exception as e:
                        print(f"❌ Lỗi khi xóa {os.path.basename(test_dir)}: {str(e)}")
                print("🎉 Dọn dẹp hoàn tất!")
            else:
                print("❌ Hủy dọn dẹp")
        else:
            print("Không có thư mục test nào để dọn dẹp")
    else:
        print("Thư mục SyncFolder không tồn tại")
        
    print("=" * 60)
    print()

def main():
    """Hàm chính"""
    while True:
        print_header()
        print_menu()
        
        try:
            choice = input("Nhập lựa chọn của bạn (0-6): ").strip()
            
            if choice == "1":
                if os.path.exists("test_full_system.py"):
                    run_test("Full System Test", "test_full_system.py")
                else:
                    print("❌ Không tìm thấy test_full_system.py")
                    
            elif choice == "2":
                if os.path.exists("test_machine_simulation.py"):
                    run_test("Machine Simulation Test", "test_machine_simulation.py")
                else:
                    print("❌ Không tìm thấy test_machine_simulation.py")
                    
            elif choice == "3":
                if os.path.exists("test_end_to_end.py"):
                    run_test("End-to-End Test", "test_end_to_end.py")
                else:
                    print("❌ Không tìm thấy test_end_to_end.py")
                    
            elif choice == "4":
                run_all_tests()
                
            elif choice == "5":
                view_test_reports()
                
            elif choice == "6":
                cleanup_test_files()
                
            elif choice == "0":
                print("👋 Tạm biệt! Hẹn gặp lại!")
                break
                
            else:
                print("❌ Lựa chọn không hợp lệ. Vui lòng chọn 0-6.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Tạm biệt! Hẹn gặp lại!")
            break
        except Exception as e:
            print(f"❌ Lỗi: {str(e)}")
            
        input("\nNhấn Enter để tiếp tục...")
        print("\n" * 2)

if __name__ == "__main__":
    main()
