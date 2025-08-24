import socket
import threading
import json
import sys
import os
from datetime import datetime

# Thêm thư mục gốc vào path để import được các module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from service.TicketService import (
    get_all_events, get_event_by_id, get_seats_by_event,
    create_booking, get_bookings_by_user, cancel_booking,
    create_event, get_event_statistics, get_seat_by_id,
    get_total_bookings_count, get_all_bookings_with_details
)
from service.UserService import login, register, get_all_users, get_user_by_id

class TicketServer:
    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        self.clients = []  # Danh sách các client đã kết nối
        self.clients_lock = threading.Lock()  # Lock để đồng bộ hóa truy cập danh sách clients

    def start_server(self):
        try:
            self.running = True
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            print("=== HỆ THỐNG ĐẶT VÉ - SERVER ===")
            print("Đang khởi động server...")
            print(f"Server sẽ chạy tại {self.host}:{self.port}")
            print("Nhấn Ctrl+C để dừng server")
            print("----------------------------------------")

            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    print(f"Kết nối mới từ {client_address}")

                    # Thêm client vào danh sách
                    with self.clients_lock:
                        self.clients.append({
                            'socket': client_socket,
                            'address': client_address,
                            'user_id': None  # Sẽ được set sau khi login
                        })
                        print(f"Tổng số client: {len(self.clients)}")

                    # Tạo thread mới để xử lý client
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address)
                    )
                    client_thread.daemon = True
                    client_thread.start()

                except socket.error as e:
                    if self.running:
                        print(f"Lỗi socket: {e}")
                    break
                    
        except Exception as e:
            print(f"Lỗi khởi động server: {e}")
        finally:
            self.stop_server()
    
    def handle_client(self, client_socket, client_address):
        try:
            while self.running:
                # Nhận dữ liệu từ client
                data = client_socket.recv(4096).decode('utf-8')
                if not data:
                    break

                try:
                    request = json.loads(data)
                    action = request.get('action', 'unknown')

                    response = self.process_request(request, client_socket)

                    # Gửi phản hồi về client
                    response_json = json.dumps(response, ensure_ascii=False, default=str)
                    client_socket.send(response_json.encode('utf-8'))

                except json.JSONDecodeError:
                    error_response = {
                        'status': 'error',
                        'message': 'Dữ liệu JSON không hợp lệ'
                    }
                    client_socket.send(json.dumps(error_response).encode('utf-8'))

        except Exception as e:
            print(f"Lỗi xử lý client {client_address}: {e}")
        finally:
            # Xóa client khỏi danh sách
            with self.clients_lock:
                self.clients = [c for c in self.clients if c['socket'] != client_socket]
                print(f"Client {client_address} đã rời. Còn lại: {len(self.clients)}")
            client_socket.close()
    
    def process_request(self, request, client_socket=None):
        action = request.get('action')
        data = request.get('data', {})
        
        try:
            if action == 'login':
                return self.handle_login(data, client_socket)
            elif action == 'register':
                return self.handle_register(data)
            elif action == 'get_events':
                return self.handle_get_events()
            elif action == 'get_event_details':
                return self.handle_get_event_details(data)
            elif action == 'get_available_seats':
                return self.handle_get_available_seats(data)
            elif action == 'get_all_seats':
                return self.handle_get_all_seats(data)
            elif action == 'book_ticket':
                return self.handle_book_ticket(data)
            elif action == 'get_user_bookings':
                return self.handle_get_user_bookings(data)
            elif action == 'cancel_booking':
                return self.handle_cancel_booking(data)
            elif action == 'create_event':
                return self.handle_create_event(data)
            elif action == 'get_event_statistics':
                return self.handle_get_event_statistics(data)
            elif action == 'get_total_bookings':
                return self.handle_get_total_bookings()
            elif action == 'get_all_bookings_details':
                return self.handle_get_all_bookings_details()
            elif action == 'set_user_id':
                return self.handle_set_user_id(data, client_socket)
            else:
                return {
                    'status': 'error',
                    'message': f'Hành động không được hỗ trợ: {action}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Lỗi xử lý yêu cầu: {str(e)}'
            }
    
    def handle_login(self, data, client_socket=None):
        username = data.get('username')
        password = data.get('password')

        user = login(username, password)
        if user:
            # Cập nhật user_id cho client
            if client_socket:
                self.update_client_user_id(client_socket, user.id)

            print(f"Đăng nhập thành công: {username} ({user.role})")

            return {
                'status': 'success',
                'message': 'Đăng nhập thành công',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'role': user.role
                }
            }
        else:
            return {
                'status': 'error',
                'message': 'Tên đăng nhập hoặc mật khẩu không đúng'
            }
    
    def handle_register(self, data):
        username = data.get('username')
        password = data.get('password')
        
        try:
            register(username, password)
            return {
                'status': 'success',
                'message': 'Đăng ký thành công'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Đăng ký thất bại: {str(e)}'
            }
    
    def handle_get_events(self):
        events = get_all_events()

        # Convert Event objects to dictionaries
        events_data = []
        for event in events:
            event_dict = {
                'id': event.id,
                'name': event.name,
                'description': event.description,
                'date': event.date.strftime('%Y-%m-%d %H:%M:%S'),
                'location': event.location
            }
            events_data.append(event_dict)

        return {
            'status': 'success',
            'data': events_data
        }
    
    def handle_get_event_details(self, data):
        event_id = data.get('event_id')
        event = get_event_by_id(event_id)
        
        if event:
            event_data = {
                'id': event.id,
                'name': event.name,
                'description': event.description,
                'date': event.date.strftime('%Y-%m-%d %H:%M:%S'),
                'location': event.location
            }
            return {
                'status': 'success',
                'data': event_data
            }
        else:
            return {
                'status': 'error',
                'message': 'Sự kiện không tồn tại'
            }
    
    def handle_get_available_seats(self, data):
        event_id = data.get('event_id')
        seats_data = get_seats_by_event(event_id, available_only=True)
        
        return {
            'status': 'success',
            'data': seats_data
        }
    
    def handle_get_all_seats(self, data):
        event_id = data.get('event_id')
        try:
            seats_data = get_seats_by_event(event_id, available_only=False)
            print(f"DEBUG: Event {event_id} has {len(seats_data)} seats")

            return {
                'status': 'success',
                'data': seats_data
            }
        except Exception as e:
            print(f"ERROR in handle_get_all_seats: {str(e)}")
            return {
                'status': 'error',
                'message': f'Lỗi tải danh sách ghế: {str(e)}'
            }
    
    def handle_book_ticket(self, data):
        user_id = data.get('user_id')
        event_id = data.get('event_id')
        seat_id = data.get('seat_id')

        # Kiểm tra quyền user - chỉ USER mới được đặt vé
        user = get_user_by_id(user_id)
        if not user:
            return {
                'status': 'error',
                'message': 'Người dùng không tồn tại'
            }

        if user.role != 'USER':
            return {
                'status': 'error',
                'message': 'Chỉ người dùng thường mới có quyền đặt vé'
            }

        booking_id, message = create_booking(user_id, event_id, seat_id)

        if booking_id:
            print(f"Đặt vé thành công - User {user_id}, Ghế {seat_id}")

            # Gửi thông báo realtime đến admin với total bookings mới
            try:
                # Lấy total bookings mới
                total_bookings = get_total_bookings_count()

                notification = {
                    'type': 'booking_count_updated',
                    'data': {
                        'total_bookings': total_bookings,
                        'booking_id': booking_id
                    }
                }

                # Gửi thông báo đến admin
                self.broadcast_to_admins(notification)
                print("Đã gửi notification đến admin")
            except Exception as e:
                print(f"Lỗi gửi thông báo: {e}")

            return {
                'status': 'success',
                'message': message,
                'booking_id': booking_id
            }
        else:
            return {
                'status': 'error',
                'message': message
            }

    def handle_get_user_bookings(self, data):
        user_id = data.get('user_id')
        bookings_data = get_bookings_by_user(user_id)

        # Convert datetime objects to strings for JSON serialization
        for booking in bookings_data:
            if booking.get('booking_date'):
                booking['booking_date'] = booking['booking_date'].strftime('%Y-%m-%d %H:%M:%S')
            if booking.get('event_date'):
                booking['event_date'] = booking['event_date'].strftime('%Y-%m-%d %H:%M:%S')

        return {
            'status': 'success',
            'data': bookings_data
        }

    def handle_cancel_booking(self, data):
        booking_id = data.get('booking_id')

        success, message = cancel_booking(booking_id)

        if success:
            return {
                'status': 'success',
                'message': message
            }
        else:
            return {
                'status': 'error',
                'message': message
            }

    def handle_create_event(self, data):
        name = data.get('name')
        description = data.get('description')
        date_str = data.get('date')
        location = data.get('location')
        seat_count = data.get('seat_count', 50)
        price_per_seat = data.get('price_per_seat', 100000)

        try:
            # Parse date string to datetime object
            event_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M')

            # Create event (only 4 parameters)
            event_id = create_event(name, description, event_date, location)

            # Create seats for the event
            from service.TicketService import create_seats_for_event
            create_seats_for_event(event_id, seat_count, price_per_seat)

            return {
                'status': 'success',
                'message': 'Tạo sự kiện thành công',
                'event_id': event_id
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Lỗi tạo sự kiện: {str(e)}'
            }

    def handle_get_event_statistics(self, data):
        event_id = data.get('event_id')
        stats = get_event_statistics(event_id)

        return {
            'status': 'success',
            'data': stats
        }

    def handle_get_total_bookings(self):
        """Lấy tổng số vé đã đặt"""
        try:
            total_count = get_total_bookings_count()
            return {
                'status': 'success',
                'data': {'total_bookings': total_count}
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Lỗi lấy tổng số booking: {str(e)}'
            }

    def handle_get_all_bookings_details(self):
        """Lấy danh sách tất cả booking với chi tiết"""
        try:
            bookings = get_all_bookings_with_details()
            return {
                'status': 'success',
                'data': bookings
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Lỗi lấy danh sách booking: {str(e)}'
            }

    def handle_set_user_id(self, data, client_socket):
        """Xử lý request set user_id cho notification socket"""
        user_id = data.get('user_id')
        if user_id:
            self.update_client_user_id(client_socket, user_id)
            return {'status': 'success', 'message': 'User ID updated'}
        return {'status': 'error', 'message': 'Invalid user ID'}

    def broadcast_to_admins(self, notification):
        """Gửi thông báo chỉ đến các admin clients"""
        with self.clients_lock:
            admin_clients = []

            # Tìm các client có user_id là admin
            for client in self.clients:
                if client.get('user_id'):
                    # Kiểm tra xem user có phải admin không
                    user = get_user_by_id(client['user_id'])
                    if user and user.role == 'ADMIN':
                        admin_clients.append(client)

            # Gửi notification chỉ đến admin clients
            disconnected_clients = []
            for client in admin_clients:
                try:
                    notification_json = json.dumps(notification, ensure_ascii=False, default=str)
                    client['socket'].send(notification_json.encode('utf-8'))
                except Exception as e:
                    print(f"Lỗi gửi notification đến admin: {e}")
                    disconnected_clients.append(client)

            # Xóa các client đã ngắt kết nối
            for client in disconnected_clients:
                if client in self.clients:
                    self.clients.remove(client)

    def update_client_user_id(self, client_socket, user_id):
        """Cập nhật user_id cho client sau khi login"""
        with self.clients_lock:
            for client in self.clients:
                if client['socket'] == client_socket:
                    client['user_id'] = user_id
                    break

    def stop_server(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        print("Server đã dừng")

if __name__ == "__main__":
    server = TicketServer()
    try:
        server.start_server()
    except KeyboardInterrupt:
        print("\nĐang dừng server...")
        server.stop_server()
