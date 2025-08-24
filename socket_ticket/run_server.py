#!/usr/bin/env python3
"""
Script khởi chạy server cho hệ thống đặt vé
"""

import sys
import os

# Thêm thư mục hiện tại vào Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from server.ticket_server import TicketServer

def main():
    print("=== HỆ THỐNG ĐẶT VÉ - SERVER ===")
    print("Đang khởi động server...")

    try:
        server = TicketServer(host='localhost', port=8888)
        print("Server sẽ chạy tại localhost:8888")
        print("Nhấn Ctrl+C để dừng server")
        print("-" * 40)

        server.start_server()
        
    except KeyboardInterrupt:
        print("\nĐang dừng server...")
    except Exception as e:
        print(f"Lỗi khởi động server: {e}")
    finally:
        print("Server đã dừng")

if __name__ == "__main__":
    main()
