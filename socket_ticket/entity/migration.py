from service.dbhelper import engine, Base, session_scope
from entity.Model import User, Event, Seat, Booking
from datetime import datetime, timedelta
import hashlib

def create_tables():
    """Tạo tất cả các bảng trong database"""
    try:
        Base.metadata.create_all(bind=engine)
        print("Đã tạo thành công tất cả các bảng")
        return True
    except Exception as e:
        print(f"Lỗi tạo bảng: {e}")
        return False

def create_sample_users():
    """Tạo dữ liệu mẫu cho bảng User"""
    try:
        with session_scope() as session:
            # Kiểm tra xem đã có user chưa
            existing_users = session.query(User).count()
            if existing_users > 0:
                print("Đã có dữ liệu user, bỏ qua việc tạo dữ liệu mẫu")
                return True

            # Tạo admin user
            admin_user = User(
                username="admin",
                password="admin123",
                role="ADMIN"
            )
            session.add(admin_user)

            # Tạo một số user thường
            users = [
                User(username="user1", password="123456", role="USER"),
                User(username="user2", password="123456", role="USER"),
                User(username="user3", password="123456", role="USER"),
                User(username="nguyenvana", password="password", role="USER"),
                User(username="tranthib", password="password", role="USER")
            ]

            for user in users:
                session.add(user)

            session.commit()
            print("Đã tạo thành công dữ liệu mẫu cho User")
            return True

    except Exception as e:
        print(f"Lỗi tạo dữ liệu mẫu User: {e}")
        return False

def create_sample_events():
    """Tạo dữ liệu mẫu cho bảng Event"""
    try:
        with session_scope() as session:
            # Kiểm tra xem đã có event chưa
            existing_events = session.query(Event).count()
            if existing_events > 0:
                print("Đã có dữ liệu event, bỏ qua việc tạo dữ liệu mẫu")
                return True

            # Tạo các sự kiện mẫu
            events = [
                Event(
                    name="Hòa nhạc mùa xuân 2024",
                    description="Chương trình hòa nhạc đặc biệt chào mừng năm mới với các ca khúc hay nhất",
                    date=datetime.now() + timedelta(days=30),
                    location="Nhà hát Lớn Hà Nội"
                ),
                Event(
                    name="Triển lãm công nghệ AI",
                    description="Triển lãm các sản phẩm và ứng dụng trí tuệ nhân tạo mới nhất",
                    date=datetime.now() + timedelta(days=45),
                    location="Trung tâm Hội nghị Quốc gia"
                ),
                Event(
                    name="Lễ hội ẩm thực Việt Nam",
                    description="Giới thiệu các món ăn đặc sản từ 63 tỉnh thành",
                    date=datetime.now() + timedelta(days=60),
                    location="Công viên Thống Nhất"
                ),
                Event(
                    name="Chương trình ca nhạc Bolero",
                    description="Đêm nhạc Bolero với sự tham gia của các ca sĩ nổi tiếng",
                    date=datetime.now() + timedelta(days=15),
                    location="Cung văn hóa hữu nghị"
                ),
                Event(
                    name="Hội thảo khởi nghiệp 2024",
                    description="Chia sẻ kinh nghiệm và xu hướng khởi nghiệp trong thời đại số",
                    date=datetime.now() + timedelta(days=20),
                    location="Đại học Bách khoa Hà Nội"
                )
            ]

            for event in events:
                session.add(event)

            session.commit()
            print("Đã tạo thành công dữ liệu mẫu cho Event")
            return True

    except Exception as e:
        print(f"Lỗi tạo dữ liệu mẫu Event: {e}")
        return False

def create_sample_seats():
    """Tạo dữ liệu mẫu cho bảng Seat"""
    try:
        with session_scope() as session:
            # Kiểm tra xem đã có seat chưa
            existing_seats = session.query(Seat).count()
            if existing_seats > 0:
                print("Đã có dữ liệu seat, bỏ qua việc tạo dữ liệu mẫu")
                return True

            # Lấy tất cả events
            events = session.query(Event).all()

            for event in events:
                # Tạo ghế cho mỗi sự kiện
                seat_count = 50  # Mỗi sự kiện có 50 ghế
                base_price = 100000  # Giá cơ bản 100,000 VND

                # Tạo ghế với giá khác nhau theo khu vực
                for i in range(1, seat_count + 1):
                    if i <= 10:  # Hàng VIP
                        price = base_price * 2
                        seat_number = f"VIP{i:02d}"
                    elif i <= 30:  # Hàng thường
                        price = base_price
                        seat_number = f"A{i-10:02d}"
                    else:  # Hàng phía sau
                        price = base_price * 0.7
                        seat_number = f"B{i-30:02d}"

                    seat = Seat(
                        event_id=event.id,
                        seat_number=seat_number,
                        price=price,
                        is_booked=False
                    )
                    session.add(seat)

            session.commit()
            print("Đã tạo thành công dữ liệu mẫu cho Seat")
            return True

    except Exception as e:
        print(f"Lỗi tạo dữ liệu mẫu Seat: {e}")
        return False

def run_migration():
    """Chạy migration hoàn chỉnh"""
    print("Bắt đầu migration...")

    # Tạo bảng
    if not create_tables():
        print("Migration thất bại: Không thể tạo bảng")
        return False

    # Tạo dữ liệu mẫu
    if not create_sample_users():
        print("Migration thất bại: Không thể tạo dữ liệu User")
        return False

    if not create_sample_events():
        print("Migration thất bại: Không thể tạo dữ liệu Event")
        return False

    if not create_sample_seats():
        print("Migration thất bại: Không thể tạo dữ liệu Seat")
        return False

    print("Migration hoàn thành thành công!")
    return True

if __name__ == "__main__":
    run_migration()
