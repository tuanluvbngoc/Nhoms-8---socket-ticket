import tkinter as tk
from tkinter import ttk, messagebox
import socket
import json
import threading
from datetime import datetime, timedelta

class TicketBookingApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Hệ thống đặt vé sự kiện")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')

        # Configure styles
        self.setup_styles()
        
        # Socket connection
        self.client_socket = None
        self.connected = False
        self.notification_listener_running = False
        self.pending_response = None
        self.response_received = threading.Event()

        # User session
        self.current_user = None
        self.total_bookings_count = 0  # Tổng số vé đã đặt trong hệ thống

        # Setup UI
        self.setup_ui()
        self.connect_to_server()

    def setup_styles(self):
        """Thiết lập styles cho giao diện"""
        style = ttk.Style()

        # Set theme
        style.theme_use('clam')

        # Configure notebook style
        style.configure('TNotebook', background='#f0f0f0', borderwidth=0)
        style.configure('TNotebook.Tab', padding=[20, 10], background='#e0e0e0',
                       foreground='#333333', focuscolor='none')
        style.map('TNotebook.Tab', background=[('selected', '#ffffff')])

        # Configure button styles with better contrast
        style.configure('Success.TButton',
                       foreground='white',
                       background='#28a745',
                       borderwidth=1,
                       focuscolor='none')
        style.map('Success.TButton',
                 background=[('active', '#218838')])

        style.configure('Danger.TButton',
                       foreground='white',
                       background='#dc3545',
                       borderwidth=1,
                       focuscolor='none')
        style.map('Danger.TButton',
                 background=[('active', '#c82333')])

        style.configure('Info.TButton',
                       foreground='white',
                       background='#17a2b8',
                       borderwidth=1,
                       focuscolor='none')
        style.map('Info.TButton',
                 background=[('active', '#138496')])

        style.configure('Primary.TButton',
                       foreground='white',
                       background='#007bff',
                       borderwidth=1,
                       focuscolor='none')
        style.map('Primary.TButton',
                 background=[('active', '#0056b3')])

        style.configure('Warning.TButton',
                       foreground='black',
                       background='#ffc107',
                       borderwidth=1,
                       focuscolor='none')
        style.map('Warning.TButton',
                 background=[('active', '#e0a800')])

        # Configure label styles with better contrast
        style.configure('Title.TLabel',
                       font=('Arial', 24, 'bold'),
                       background='#f0f0f0',
                       foreground='#2c3e50')
        style.configure('Heading.TLabel',
                       font=('Arial', 14, 'bold'),
                       background='#f0f0f0',
                       foreground='#34495e')
        style.configure('Status.TLabel',
                       font=('Arial', 10),
                       background='#f0f0f0',
                       foreground='#2c3e50')

        # Configure frame styles
        style.configure('TLabelFrame', background='#f0f0f0', foreground='#2c3e50')
        style.configure('TLabelFrame.Label', background='#f0f0f0', foreground='#2c3e50', font=('Arial', 11, 'bold'))

        # Configure entry styles
        style.configure('TEntry', fieldbackground='white', borderwidth=1)

        # Configure treeview styles
        style.configure('Treeview', background='white', foreground='black', fieldbackground='white')
        style.configure('Treeview.Heading', background='#e0e0e0', foreground='#2c3e50', font=('Arial', 10, 'bold'))
        
    def setup_ui(self):
        # Main container
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Header frame
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        # Title
        title_label = ttk.Label(header_frame, text="HỆ THỐNG ĐẶT VÉ SỰ KIỆN",
                               style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Connection status
        self.status_frame = ttk.Frame(header_frame)
        self.status_frame.pack(side=tk.RIGHT)

        self.status_label = ttk.Label(self.status_frame, text="Chưa kết nối",
                                     style='Status.TLabel', foreground="red")
        self.status_label.pack(side=tk.LEFT, padx=(0, 10))

        self.connect_btn = ttk.Button(self.status_frame, text="Kết nối",
                                     command=self.connect_to_server, style='Primary.TButton')
        self.connect_btn.pack(side=tk.RIGHT)

        # Separator
        separator = ttk.Separator(self.main_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 15))

        # Notebook for different sections
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Login tab
        self.setup_login_tab()

        # Register tab
        self.setup_register_tab()

        # Events tab
        self.setup_events_tab()

        # My Bookings tab
        self.setup_bookings_tab()

        # Admin tab (only for admin users)
        self.setup_admin_tab()

        # Initially disable tabs except login and register
        self.notebook.tab(2, state='disabled')  # Events
        self.notebook.tab(3, state='disabled')  # Bookings
        self.notebook.tab(4, state='disabled')  # Admin
        
    def setup_login_tab(self):
        # Login frame
        login_frame = ttk.Frame(self.notebook)
        self.notebook.add(login_frame, text="Đăng nhập")

        # Center container
        center_frame = ttk.Frame(login_frame)
        center_frame.pack(expand=True, fill=tk.BOTH)

        # Login form
        self.login_form_frame = ttk.LabelFrame(center_frame, text="Đăng nhập hệ thống", padding=40)
        self.login_form_frame.pack(expand=True, padx=100, pady=50)

        # Title
        title_label = ttk.Label(self.login_form_frame, text="ĐĂNG NHẬP", style='Heading.TLabel')
        title_label.pack(pady=(0, 30))

        # Username
        ttk.Label(self.login_form_frame, text="Tên đăng nhập:", font=('Arial', 11)).pack(anchor=tk.W, pady=(0, 5))
        self.login_username = ttk.Entry(self.login_form_frame, width=40, font=('Arial', 11))
        self.login_username.pack(pady=(0, 20))

        # Password
        ttk.Label(self.login_form_frame, text="Mật khẩu:", font=('Arial', 11)).pack(anchor=tk.W, pady=(0, 5))
        self.login_password = ttk.Entry(self.login_form_frame, show="*", width=40, font=('Arial', 11))
        self.login_password.pack(pady=(0, 30))

        # Login button
        ttk.Button(self.login_form_frame, text="ĐĂNG NHẬP", command=self.login,
                  style='Success.TButton', width=25).pack(pady=10)

        # Switch to register
        switch_frame = ttk.Frame(self.login_form_frame)
        switch_frame.pack(pady=20)
        ttk.Label(switch_frame, text="Chưa có tài khoản?", font=('Arial', 10)).pack(side=tk.LEFT)
        ttk.Button(switch_frame, text="Đăng ký ngay",
                  command=lambda: self.notebook.select(1)).pack(side=tk.LEFT, padx=(10, 0))

        # User info section (hidden initially)
        self.user_info_frame = ttk.LabelFrame(center_frame, text="Thông tin người dùng", padding=40)

        self.user_info_label = ttk.Label(self.user_info_frame, text="", font=('Arial', 12))
        self.user_info_label.pack(pady=20)

        ttk.Button(self.user_info_frame, text="ĐĂNG XUẤT", command=self.logout,
                  style='Danger.TButton', width=20).pack(pady=15)

    def setup_register_tab(self):
        # Register frame
        register_frame = ttk.Frame(self.notebook)
        self.notebook.add(register_frame, text="Đăng ký")

        # Center container
        center_frame = ttk.Frame(register_frame)
        center_frame.pack(expand=True, fill=tk.BOTH)

        # Register form
        form_frame = ttk.LabelFrame(center_frame, text="Tạo tài khoản mới", padding=40)
        form_frame.pack(expand=True, padx=100, pady=50)

        # Title
        title_label = ttk.Label(form_frame, text="ĐĂNG KÝ TÀI KHOẢN", style='Heading.TLabel')
        title_label.pack(pady=(0, 30))

        # Username
        ttk.Label(form_frame, text="Tên đăng nhập:", font=('Arial', 11)).pack(anchor=tk.W, pady=(0, 5))
        self.register_username = ttk.Entry(form_frame, width=40, font=('Arial', 11))
        self.register_username.pack(pady=(0, 15))

        # Password
        ttk.Label(form_frame, text="Mật khẩu:", font=('Arial', 11)).pack(anchor=tk.W, pady=(0, 5))
        self.register_password = ttk.Entry(form_frame, show="*", width=40, font=('Arial', 11))
        self.register_password.pack(pady=(0, 15))

        # Confirm password
        ttk.Label(form_frame, text="Xác nhận mật khẩu:", font=('Arial', 11)).pack(anchor=tk.W, pady=(0, 5))
        self.register_confirm = ttk.Entry(form_frame, show="*", width=40, font=('Arial', 11))
        self.register_confirm.pack(pady=(0, 30))

        # Register button
        ttk.Button(form_frame, text="TẠO TÀI KHOẢN", command=self.register,
                  style='Primary.TButton', width=25).pack(pady=10)

        # Switch to login
        switch_frame = ttk.Frame(form_frame)
        switch_frame.pack(pady=20)
        ttk.Label(switch_frame, text="Đã có tài khoản?", font=('Arial', 10)).pack(side=tk.LEFT)
        ttk.Button(switch_frame, text="Đăng nhập ngay",
                  command=lambda: self.notebook.select(0)).pack(side=tk.LEFT, padx=(10, 0))
        
    def setup_events_tab(self):
        events_frame = ttk.Frame(self.notebook)
        self.notebook.add(events_frame, text="Sự kiện")

        # Events list
        list_frame = ttk.LabelFrame(events_frame, text="Danh sách sự kiện", padding=15)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Treeview for events
        columns = ('ID', 'Tên sự kiện', 'Ngày', 'Địa điểm')
        self.events_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.events_tree.heading(col, text=col)
            self.events_tree.column(col, width=150)
        
        self.events_tree.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        self.events_btn_frame = ttk.Frame(list_frame)
        self.events_btn_frame.pack(fill=tk.X, pady=10)

        ttk.Button(self.events_btn_frame, text="Làm mới", command=self.refresh_events,
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(self.events_btn_frame, text="Xem chi tiết", command=self.view_event_details).pack(side=tk.LEFT, padx=5)

        # Nút đặt vé - chỉ hiển thị cho USER
        self.book_ticket_btn = ttk.Button(self.events_btn_frame, text="Đặt vé", command=self.book_ticket,
                                         style='Success.TButton')
        # Ẩn ban đầu, sẽ hiển thị khi login với role USER
        # self.book_ticket_btn.pack(side=tk.LEFT, padx=5)
        
    def setup_bookings_tab(self):
        bookings_frame = ttk.Frame(self.notebook)
        self.notebook.add(bookings_frame, text="Vé của tôi")

        # Bookings list
        list_frame = ttk.LabelFrame(bookings_frame, text="Danh sách vé đã đặt", padding=15)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Treeview for bookings
        columns = ('ID', 'Sự kiện', 'Ghế', 'Giá', 'Ngày đặt', 'Trạng thái')
        self.bookings_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.bookings_tree.heading(col, text=col)
            self.bookings_tree.column(col, width=120)
        
        self.bookings_tree.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="Làm mới", command=self.refresh_bookings,
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Hủy vé", command=self.cancel_booking,
                  style='Danger.TButton').pack(side=tk.LEFT, padx=5)
        
    def setup_admin_tab(self):
        admin_frame = ttk.Frame(self.notebook)
        self.notebook.add(admin_frame, text="Quản trị")

        # Notification section for admin
        notification_frame = ttk.LabelFrame(admin_frame, text="Thông báo đặt vé", padding=15)
        notification_frame.pack(fill=tk.X, padx=10, pady=10)

        self.booking_notification_label = ttk.Label(notification_frame,
                                                   text="Đang tải...",
                                                   font=('Arial', 12))
        self.booking_notification_label.pack(pady=10)

        # Buttons frame
        btn_frame = ttk.Frame(notification_frame)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Làm mới",
                  command=self.refresh_booking_count,
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Chi tiết",
                  command=self.show_booking_details,
                  style='Info.TButton').pack(side=tk.LEFT, padx=5)

        # Create event section
        create_frame = ttk.LabelFrame(admin_frame, text="Tạo sự kiện mới", padding=20)
        create_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Event form
        form_frame = ttk.Frame(create_frame)
        form_frame.pack(fill=tk.X)
        
        # Left column
        left_frame = ttk.Frame(form_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        ttk.Label(left_frame, text="Tên sự kiện:").pack(anchor=tk.W)
        self.event_name = ttk.Entry(left_frame, width=40)
        self.event_name.pack(pady=(0, 10))
        
        ttk.Label(left_frame, text="Mô tả:").pack(anchor=tk.W)
        self.event_description = tk.Text(left_frame, height=4, width=40)
        self.event_description.pack(pady=(0, 10))
        
        # Right column
        right_frame = ttk.Frame(form_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        ttk.Label(right_frame, text="Ngày sự kiện:").pack(anchor=tk.W)

        # Date input frame
        date_frame = ttk.Frame(right_frame)
        date_frame.pack(fill=tk.X, pady=(0, 10))

        self.event_date = ttk.Entry(date_frame, width=30)
        self.event_date.pack(side=tk.LEFT, padx=(0, 5))

        # Quick date buttons
        ttk.Button(date_frame, text="Hôm nay",
                  command=lambda: self.set_date_today()).pack(side=tk.LEFT, padx=2)
        ttk.Button(date_frame, text="Ngày mai",
                  command=lambda: self.set_date_tomorrow()).pack(side=tk.LEFT, padx=2)
        ttk.Button(date_frame, text="Tuần sau",
                  command=lambda: self.set_date_next_week()).pack(side=tk.LEFT, padx=2)

        # Format hint
        ttk.Label(right_frame, text="Định dạng: YYYY-MM-DD HH:MM (VD: 2024-12-25 19:30)",
                 font=('Arial', 9), foreground='gray').pack(anchor=tk.W)
        
        ttk.Label(right_frame, text="Địa điểm:").pack(anchor=tk.W)
        self.event_location = ttk.Entry(right_frame, width=40)
        self.event_location.pack(pady=(0, 10))

        # Số ghế cố định - không cho phép thay đổi
        ttk.Label(right_frame, text="Số ghế: 50 ghế (cố định)",
                 font=('Arial', 10), foreground='gray').pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(right_frame, text="Giá vé:").pack(anchor=tk.W)
        self.seat_price = ttk.Entry(right_frame, width=40)
        self.seat_price.insert(0, "100000")
        self.seat_price.pack(pady=(0, 10))
        
        ttk.Button(create_frame, text="Tạo sự kiện", command=self.create_event).pack(pady=10)

    def connect_to_server(self):
        try:
            if self.client_socket:
                self.client_socket.close()

            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect(('localhost', 8888))
            self.connected = True

            # Bắt đầu listener cho notifications
            self.start_notification_listener()

            self.status_label.config(text="Đã kết nối", foreground="green")
            self.connect_btn.config(text="Ngắt kết nối", command=self.disconnect_from_server)

        except Exception as e:
            self.connected = False
            self.status_label.config(text=f"Lỗi kết nối - {str(e)}", foreground="red")
            messagebox.showerror("Lỗi kết nối", f"Không thể kết nối đến server: {str(e)}")
    
    def disconnect_from_server(self):
        self.notification_listener_running = False
        if self.client_socket:
            self.client_socket.close()
        self.connected = False
        self.status_label.config(text="Đã ngắt kết nối", foreground="red")
        self.connect_btn.config(text="Kết nối", command=self.connect_to_server)
    
    def send_request(self, action, data=None):
        if not self.connected:
            messagebox.showerror("Lỗi", "Chưa kết nối đến server")
            return None

        try:
            # Tạo socket mới cho request
            request_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            request_socket.connect(('localhost', 8888))

            request = {
                'action': action,
                'data': data or {}
            }

            request_json = json.dumps(request, ensure_ascii=False)
            request_socket.send(request_json.encode('utf-8'))

            # Nhận response
            response_data = b''
            while True:
                chunk = request_socket.recv(4096)
                if not chunk:
                    break
                response_data += chunk
                try:
                    response = json.loads(response_data.decode('utf-8'))
                    break
                except json.JSONDecodeError:
                    continue

            request_socket.close()

            # Nếu là login thành công, cập nhật user_id cho notification socket
            if action == 'login' and response and response.get('status') == 'success':
                user_id = response.get('user', {}).get('id')
                if user_id:
                    self.send_user_id_to_notification_socket(user_id)

            return response

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi giao tiếp với server: {str(e)}")
            return None

    def start_notification_listener(self):
        """Bắt đầu thread để lắng nghe notifications từ server"""
        self.notification_listener_running = True
        listener_thread = threading.Thread(target=self.notification_listener)
        listener_thread.daemon = True
        listener_thread.start()

    def notification_listener(self):
        """Thread để lắng nghe notifications và responses từ server"""
        while self.notification_listener_running and self.connected:
            try:
                if self.client_socket:
                    response_data = self.client_socket.recv(8192).decode('utf-8')
                    if response_data:
                        try:
                            response = json.loads(response_data)
                        except json.JSONDecodeError:
                            continue  # Bỏ qua dữ liệu JSON không hợp lệ

                        # Kiểm tra xem đây là notification hay response
                        if response.get('type') in ['booking_created', 'booking_cancelled', 'seat_updated', 'booking_count_updated']:
                            # Đây là notification
                            self.handle_notification(response)
                        else:
                            # Đây là response cho request
                            self.pending_response = response
                            self.response_received.set()

            except Exception as e:
                if self.notification_listener_running:
                    print(f"Lỗi notification listener: {e}")
                break

    def handle_notification(self, notification):
        """Xử lý notification từ server"""
        try:
            notification_type = notification.get('type')
            message = notification.get('message', '')
            data = notification.get('data', {})

            # Kiểm tra xem notification có phải từ chính user này không
            notification_user_id = data.get('user_id')
            current_user_id = self.current_user.get('id') if self.current_user else None

            # Chỉ hiển thị notification nếu không phải từ chính user này
            should_show_popup = notification_user_id != current_user_id

            if notification_type == 'booking_created':
                # Chỉ hiển thị popup cho user khác
                if should_show_popup:
                    self.root.after(0, lambda: self.show_notification(f"Thông báo: {message}"))

                # Cập nhật tổng số booking cho admin
                if self.current_user and self.current_user['role'] == 'ADMIN':
                    self.root.after(0, self.refresh_booking_count)

            elif notification_type == 'booking_count_updated':
                # Nhận notification realtime về số booking mới
                if self.current_user and self.current_user['role'] == 'ADMIN':
                    total_bookings = data.get('total_bookings', 0)
                    self.root.after(0, lambda: self.update_booking_count_display(total_bookings))

                # Luôn refresh dữ liệu để cập nhật trạng thái ghế
                self.root.after(0, self.refresh_events)
                if self.current_user:
                    self.root.after(0, self.refresh_bookings)

            elif notification_type == 'booking_cancelled':
                if should_show_popup:
                    self.root.after(0, lambda: self.show_notification(f"Thông báo: {message}"))

                self.root.after(0, self.refresh_events)
                if self.current_user:
                    self.root.after(0, self.refresh_bookings)

        except Exception as e:
            pass  # Bỏ qua lỗi notification

    def show_notification(self, message):
        """Hiển thị notification popup"""
        messagebox.showinfo("Thông báo trực tiếp", message)

    def refresh_booking_count(self):
        """Làm mới tổng số booking"""
        if not hasattr(self, 'booking_notification_label'):
            return

        response = self.send_request('get_total_bookings')

        if response and response.get('status') == 'success':
            total = response.get('data', {}).get('total_bookings', 0)
            self.total_bookings_count = total
            self.booking_notification_label.config(
                text=f"Tổng số vé đã đặt: {total}",
                foreground="blue"
            )
        else:
            error_msg = response.get('message', 'Không có phản hồi') if response else 'Không có phản hồi'
            self.booking_notification_label.config(
                text=f"Lỗi tải dữ liệu: {error_msg}",
                foreground="red"
            )

    def show_booking_details(self):
        """Hiển thị chi tiết tất cả booking"""
        response = self.send_request('get_all_bookings_details')

        if not response or response.get('status') != 'success':
            error_msg = response.get('message', 'Không có phản hồi') if response else 'Không có phản hồi'
            messagebox.showerror("Lỗi", f"Không thể tải danh sách booking: {error_msg}")
            return

        bookings = response.get('data', [])

        # Tạo popup window
        detail_window = tk.Toplevel(self.root)
        detail_window.title("Chi tiết tất cả booking")
        detail_window.geometry("800x600")
        detail_window.grab_set()

        # Title
        title_label = ttk.Label(detail_window, text="DANH SÁCH TẤT CẢ BOOKING",
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=10)

        # Treeview frame
        tree_frame = ttk.Frame(detail_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Treeview
        columns = ('ID', 'User', 'Sự kiện', 'Ghế', 'Giá', 'Ngày đặt', 'Trạng thái')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        # Pack treeview and scrollbar
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Add data
        for booking in bookings:
            # Parse booking_date if it's a string
            booking_date_str = ''
            if booking['booking_date']:
                try:
                    if isinstance(booking['booking_date'], str):
                        from datetime import datetime
                        booking_date = datetime.fromisoformat(booking['booking_date'].replace('Z', '+00:00'))
                        booking_date_str = booking_date.strftime('%Y-%m-%d %H:%M')
                    else:
                        booking_date_str = booking['booking_date'].strftime('%Y-%m-%d %H:%M')
                except:
                    booking_date_str = str(booking['booking_date'])

            tree.insert('', tk.END, values=(
                booking['id'],
                booking['user_name'],
                booking['event_name'],
                booking['seat_number'],
                f"{booking['seat_price']:,.0f} VND",
                booking_date_str,
                booking['status']
            ))

        # Close button
        ttk.Button(detail_window, text="Đóng",
                  command=detail_window.destroy).pack(pady=10)

    def set_date_today(self):
        """Set ngày hôm nay với giờ 19:00"""
        today = datetime.now().replace(hour=19, minute=0, second=0, microsecond=0)
        self.event_date.delete(0, tk.END)
        self.event_date.insert(0, today.strftime('%Y-%m-%d %H:%M'))

    def set_date_tomorrow(self):
        """Set ngày mai với giờ 19:00"""
        tomorrow = (datetime.now() + timedelta(days=1)).replace(hour=19, minute=0, second=0, microsecond=0)
        self.event_date.delete(0, tk.END)
        self.event_date.insert(0, tomorrow.strftime('%Y-%m-%d %H:%M'))

    def set_date_next_week(self):
        """Set tuần sau với giờ 19:00"""
        next_week = (datetime.now() + timedelta(days=7)).replace(hour=19, minute=0, second=0, microsecond=0)
        self.event_date.delete(0, tk.END)
        self.event_date.insert(0, next_week.strftime('%Y-%m-%d %H:%M'))
    
    def login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()

        if not username or not password:
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin")
            return

        response = self.send_request('login', {
            'username': username,
            'password': password
        })

        if response and response.get('status') == 'success':
            self.current_user = response.get('user')
            messagebox.showinfo("Thành công", "Đăng nhập thành công!")

            # Update UI - ẩn form đăng nhập, hiển thị thông tin user
            self.login_form_frame.pack_forget()
            self.user_info_label.config(text=f"Xin chào, {self.current_user['username']} ({self.current_user['role']})")
            self.user_info_frame.pack(expand=True, padx=100, pady=50)

            # Enable tabs
            self.notebook.tab(2, state='normal')  # Events

            # Hiển thị/ẩn tab và nút dựa trên role
            if self.current_user['role'] == 'ADMIN':
                self.notebook.tab(3, state='disabled')  # Ẩn tab "Vé của tôi" cho admin
                self.notebook.tab(4, state='normal')  # Admin
                # Admin không được đặt vé
                self.book_ticket_btn.pack_forget()
                # Load booking count cho admin (không cần auto-refresh, dùng socket notification)
                self.refresh_booking_count()
            else:
                self.notebook.tab(3, state='normal')  # Bookings cho USER
                self.notebook.tab(4, state='disabled')  # Ẩn tab Admin cho USER
                # USER được đặt vé
                self.book_ticket_btn.pack(side=tk.LEFT, padx=5)

            # Switch to events tab
            self.notebook.select(2)
            self.refresh_events()

            # Clear login fields
            self.login_username.delete(0, tk.END)
            self.login_password.delete(0, tk.END)

        else:
            error_msg = response.get('message', 'Đăng nhập thất bại') if response else 'Lỗi kết nối'
            messagebox.showerror("Lỗi", error_msg)

    def register(self):
        username = self.register_username.get().strip()
        password = self.register_password.get().strip()
        confirm = self.register_confirm.get().strip()

        if not username or not password or not confirm:
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin")
            return

        if password != confirm:
            messagebox.showerror("Lỗi", "Mật khẩu xác nhận không khớp")
            return

        response = self.send_request('register', {
            'username': username,
            'password': password
        })

        if response and response.get('status') == 'success':
            messagebox.showinfo("Thành công", "Đăng ký thành công! Vui lòng đăng nhập.")

            # Clear register fields
            self.register_username.delete(0, tk.END)
            self.register_password.delete(0, tk.END)
            self.register_confirm.delete(0, tk.END)

            # Switch to login tab
            self.notebook.select(0)

        else:
            error_msg = response.get('message', 'Đăng ký thất bại') if response else 'Lỗi kết nối'
            messagebox.showerror("Lỗi", error_msg)

    def logout(self):
        self.current_user = None

        # Update UI - ẩn thông tin user, hiển thị lại form đăng nhập
        self.user_info_frame.pack_forget()
        self.login_form_frame.pack(expand=True, padx=100, pady=50)

        # Disable tabs
        self.notebook.tab(2, state='disabled')  # Events
        self.notebook.tab(3, state='disabled')  # Bookings
        self.notebook.tab(4, state='disabled')  # Admin

        # Ẩn nút đặt vé
        self.book_ticket_btn.pack_forget()

        # Switch back to login tab
        self.notebook.select(0)

        # Clear data
        self.events_tree.delete(*self.events_tree.get_children())
        self.bookings_tree.delete(*self.bookings_tree.get_children())

        messagebox.showinfo("Thông báo", "Đã đăng xuất thành công")

    def refresh_events(self):
        response = self.send_request('get_events')

        if response and response.get('status') == 'success':
            # Clear existing data
            self.events_tree.delete(*self.events_tree.get_children())

            # Add new data
            for event in response.get('data', []):
                self.events_tree.insert('', tk.END, values=(
                    event['id'],
                    event['name'],
                    event['date'],
                    event['location']
                ))
        else:
            error_msg = response.get('message', 'Lỗi tải danh sách sự kiện') if response else 'Lỗi kết nối'
            messagebox.showerror("Lỗi", error_msg)

    def view_event_details(self):
        selection = self.events_tree.selection()
        if not selection:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một sự kiện")
            return

        item = self.events_tree.item(selection[0])
        event_id = item['values'][0]

        response = self.send_request('get_event_details', {'event_id': event_id})

        if response and response.get('status') == 'success':
            event = response.get('data')
            details = f"""
Tên sự kiện: {event['name']}
Mô tả: {event['description']}
Ngày: {event['date']}
Địa điểm: {event['location']}
            """
            messagebox.showinfo("Chi tiết sự kiện", details)
        else:
            error_msg = response.get('message', 'Lỗi tải chi tiết sự kiện') if response else 'Lỗi kết nối'
            messagebox.showerror("Lỗi", error_msg)

    def book_ticket(self):
        selection = self.events_tree.selection()
        if not selection:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một sự kiện")
            return

        item = self.events_tree.item(selection[0])
        event_id = item['values'][0]
        event_name = item['values'][1]

        # Open seat selection window
        self.open_seat_selection(event_id, event_name)

    def refresh_bookings(self):
        if not self.current_user:
            return

        response = self.send_request('get_user_bookings', {'user_id': self.current_user['id']})

        if response and response.get('status') == 'success':
            # Clear existing data
            self.bookings_tree.delete(*self.bookings_tree.get_children())

            # Add new data
            for booking in response.get('data', []):
                self.bookings_tree.insert('', tk.END, values=(
                    booking['id'],
                    booking['event_name'],
                    booking['seat_number'],
                    f"{booking['seat_price']:,.0f} VND",
                    booking['booking_date'],
                    booking['status']
                ))
        else:
            error_msg = response.get('message', 'Lỗi tải danh sách vé') if response else 'Lỗi kết nối'
            messagebox.showerror("Lỗi", error_msg)

    def cancel_booking(self):
        selection = self.bookings_tree.selection()
        if not selection:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một vé để hủy")
            return

        item = self.bookings_tree.item(selection[0])
        booking_id = item['values'][0]
        status = item['values'][5]

        if status != 'CONFIRMED':
            messagebox.showwarning("Cảnh báo", "Chỉ có thể hủy vé đã xác nhận")
            return

        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn hủy vé này?"):
            response = self.send_request('cancel_booking', {'booking_id': booking_id})

            if response and response.get('status') == 'success':
                messagebox.showinfo("Thành công", response.get('message'))
                self.refresh_bookings()
            else:
                error_msg = response.get('message', 'Lỗi hủy vé') if response else 'Lỗi kết nối'
                messagebox.showerror("Lỗi", error_msg)

    def create_event(self):
        name = self.event_name.get().strip()
        description = self.event_description.get(1.0, tk.END).strip()
        date_str = self.event_date.get().strip()
        location = self.event_location.get().strip()
        seat_price = self.seat_price.get().strip()

        if not all([name, description, date_str, location, seat_price]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin")
            return

        try:
            seat_count = 50  # Số ghế cố định
            seat_price = float(seat_price)
            # Validate date format
            datetime.strptime(date_str, '%Y-%m-%d %H:%M')
        except ValueError:
            messagebox.showerror("Lỗi", "Định dạng dữ liệu không hợp lệ")
            return

        response = self.send_request('create_event', {
            'name': name,
            'description': description,
            'date': date_str,
            'location': location,
            'seat_count': seat_count,
            'price_per_seat': seat_price
        })

        if response and response.get('status') == 'success':
            messagebox.showinfo("Thành công", "Tạo sự kiện thành công!")

            # Clear form
            self.event_name.delete(0, tk.END)
            self.event_description.delete(1.0, tk.END)
            self.event_date.delete(0, tk.END)
            self.event_location.delete(0, tk.END)
            self.seat_price.delete(0, tk.END)
            self.seat_price.insert(0, "100000")

            # Refresh events list
            self.refresh_events()

        else:
            error_msg = response.get('message', 'Lỗi tạo sự kiện') if response else 'Lỗi kết nối'
            messagebox.showerror("Lỗi", error_msg)

    def open_seat_selection(self, event_id, event_name):
        # Create seat selection window
        seat_window = tk.Toplevel(self.root)
        seat_window.title(f"Chọn ghế - {event_name}")
        seat_window.geometry("650x550")
        seat_window.grab_set()

        # Title
        title_label = ttk.Label(seat_window, text=f"Chọn ghế cho: {event_name}",
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=(10, 5))

        # Get all seats (both available and booked)
        response = self.send_request('get_all_seats', {'event_id': event_id})

        if not response or response.get('status') != 'success':
            messagebox.showerror("Lỗi", "Không thể tải danh sách ghế")
            seat_window.destroy()
            return

        seats = response.get('data', [])

        if not seats:
            messagebox.showinfo("Thông báo", "Không có ghế nào cho sự kiện này")
            seat_window.destroy()
            return

        # Kiểm tra có ghế trống không
        available_seats = [seat for seat in seats if seat['is_available']]
        if not available_seats:
            messagebox.showinfo("Thông báo", "Không còn ghế trống cho sự kiện này")
            seat_window.destroy()
            return

        # Seats frame
        seats_frame = ttk.LabelFrame(seat_window, text="Chọn ghế (Đỏ: đã đặt, Xanh: có thể chọn)", padding=10)
        seats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))

        # Create scrollable frame
        canvas = tk.Canvas(seats_frame)
        scrollbar = ttk.Scrollbar(seats_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Selected seat variable
        selected_seat = tk.StringVar()

        # Configure grid columns to be uniform
        for i in range(5):
            scrollable_frame.grid_columnconfigure(i, weight=1, uniform="seat")

        # Create seat buttons
        row = 0
        col = 0
        for seat in seats:
            seat_text = f"{seat['seat_number']}\n{seat['price']:,.0f} VND"

            if not seat['is_available']:
                # Ghế đã đặt - hiển thị nhưng không cho chọn
                seat_label = ttk.Label(
                    scrollable_frame,
                    text=f"{seat_text}\n(Đã đặt)",
                    foreground="red",
                    background="lightgray",
                    relief="solid",
                    borderwidth=1,
                    padding=3
                )
                seat_label.grid(row=row, column=col, padx=2, pady=2, sticky="ew")
            else:
                # Ghế trống - có thể chọn
                seat_radio = ttk.Radiobutton(
                    scrollable_frame,
                    text=seat_text,
                    variable=selected_seat,
                    value=seat['id']
                )
                seat_radio.grid(row=row, column=col, padx=2, pady=2, sticky="ew")

            col += 1
            if col >= 5:  # 5 seats per row
                col = 0
                row += 1

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Buttons frame
        btn_frame = ttk.Frame(seat_window)
        btn_frame.pack(fill=tk.X, padx=10, pady=(5, 10))

        def confirm_booking():
            seat_id = selected_seat.get()
            if not seat_id:
                messagebox.showwarning("Cảnh báo", "Vui lòng chọn một ghế")
                return

            # Find selected seat info (chỉ trong ghế available)
            selected_seat_info = next((s for s in available_seats if str(s['id']) == seat_id), None)
            if not selected_seat_info:
                messagebox.showerror("Lỗi", "Ghế không hợp lệ")
                return

            # Confirm booking
            confirm_msg = f"Xác nhận đặt ghế {selected_seat_info['seat_number']} với giá {selected_seat_info['price']:,.0f} VND?"
            if messagebox.askyesno("Xác nhận đặt vé", confirm_msg):
                response = self.send_request('book_ticket', {
                    'user_id': self.current_user['id'],
                    'event_id': event_id,
                    'seat_id': int(seat_id)
                })

                if response and response.get('status') == 'success':
                    messagebox.showinfo("Thành công", response.get('message'))
                    seat_window.destroy()
                    self.refresh_bookings()
                else:
                    error_msg = response.get('message', 'Lỗi đặt vé') if response else 'Lỗi kết nối'
                    messagebox.showerror("Lỗi", error_msg)

        ttk.Button(btn_frame, text="Đặt vé", command=confirm_booking).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Hủy", command=seat_window.destroy).pack(side=tk.RIGHT, padx=5)

    def run(self):
        self.root.mainloop()
        if self.client_socket:
            self.client_socket.close()

    def send_user_id_to_notification_socket(self, user_id):
        """Gửi user_id đến notification socket để server biết client này là ai"""
        try:
            user_id_request = {
                'action': 'set_user_id',
                'data': {'user_id': user_id}
            }
            user_id_json = json.dumps(user_id_request, ensure_ascii=False)
            self.client_socket.send(user_id_json.encode('utf-8'))
        except Exception as e:
            pass

    def update_booking_count_display(self, total_bookings):
        """Cập nhật hiển thị số vé từ socket notification"""
        if hasattr(self, 'booking_notification_label'):
            self.total_bookings_count = total_bookings
            self.booking_notification_label.config(
                text=f"Tổng số vé đã đặt: {total_bookings}",
                foreground="blue"
            )

if __name__ == "__main__":
    app = TicketBookingApp()
    app.run()
