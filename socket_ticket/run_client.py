#!/usr/bin/env python3
"""
Script khởi chạy client cho hệ thống đặt vé
"""

import sys
import os

# Thêm thư mục hiện tại vào Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from client.main_app import TicketBookingApp

def main():
    print("=== HỆ THỐNG ĐẶT VÉ - CLIENT ===")
    print("Đang khởi động ứng dụng...")
    
    try:
        app = TicketBookingApp()
        app.run()
        
    except Exception as e:
        print(f"Lỗi khởi động ứng dụng: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
