from service.dbhelper import session_scope
from entity.Model import Event, Seat, Booking, User
from datetime import datetime
from sqlalchemy import and_

# Event Service
def create_event(name, description, date, location):
    with session_scope() as session:
        event = Event(
            name=name,
            description=description,
            date=date,
            location=location
        )
        session.add(event)
        session.flush()
        return event.id

def create_seats_for_event(event_id, seat_count, price_per_seat):
    """Tạo ghế cho sự kiện"""
    with session_scope() as session:
        for i in range(1, seat_count + 1):
            seat = Seat(
                event_id=event_id,
                seat_number=f"A{i:02d}",  # A01, A02, A03...
                price=price_per_seat,
                is_booked=False  # Ghế chưa được đặt
            )
            session.add(seat)

def get_all_events():
    with session_scope() as session:
        return session.query(Event).filter(Event.is_deleted == False).all()

def get_event_by_id(event_id):
    with session_scope() as session:
        return session.query(Event).filter(
            and_(Event.id == event_id, Event.is_deleted == False)
        ).first()

def update_event(event_id, name=None, description=None, date=None, location=None):
    with session_scope() as session:
        event = session.query(Event).filter(Event.id == event_id).first()
        if event:
            if name: event.name = name
            if description: event.description = description
            if date: event.date = date
            if location: event.location = location
            event.updated_date = datetime.now()
            return True
        return False

def delete_event(event_id):
    with session_scope() as session:
        event = session.query(Event).filter(Event.id == event_id).first()
        if event:
            event.is_deleted = True
            event.updated_date = datetime.now()
            return True
        return False

# Seat Service
def create_seats_for_event(event_id, seat_count, price_per_seat):
    with session_scope() as session:
        seats = []
        for i in range(1, seat_count + 1):
            seat = Seat(
                event_id=event_id,
                seat_number=f"A{i:02d}",
                price=price_per_seat,
                is_booked=False
            )
            session.add(seat)
            seats.append(seat)
        session.flush()
        return [seat.id for seat in seats]

def get_seats_by_event(event_id, available_only=False):
    with session_scope() as session:
        query = session.query(Seat).filter(
            and_(Seat.event_id == event_id, Seat.is_deleted == False)
        )

        if available_only:
            query = query.filter(Seat.is_booked == False)

        seats = query.all()

        # Convert to dict format
        seats_data = []
        for seat in seats:
            seat_dict = {
                'id': seat.id,
                'seat_number': seat.seat_number,
                'price': seat.price,
                'is_available': not seat.is_booked  # Convert is_booked to is_available
            }
            seats_data.append(seat_dict)

        return seats_data

def get_available_seats(event_id):
    with session_scope() as session:
        return session.query(Seat).filter(
            and_(
                Seat.event_id == event_id,
                Seat.is_booked == False,
                Seat.is_deleted == False
            )
        ).all()

def get_seat_by_id(seat_id):
    with session_scope() as session:
        return session.query(Seat).filter(
            and_(Seat.id == seat_id, Seat.is_deleted == False)
        ).first()

def get_seat_by_id(seat_id):
    with session_scope() as session:
        return session.query(Seat).filter(
            and_(Seat.id == seat_id, Seat.is_deleted == False)
        ).first()

# Booking Service
def create_booking(user_id, event_id, seat_id):
    with session_scope() as session:
        # Kiểm tra ghế còn trống không với lock để tránh race condition
        seat = session.query(Seat).filter(
            Seat.id == seat_id,
            Seat.is_booked == False,
            Seat.is_deleted == False
        ).with_for_update().first()

        if not seat:
            return None, "Ghế đã được đặt hoặc không tồn tại"

        # Kiểm tra user đã đặt ghế này chưa
        existing_booking = session.query(Booking).filter(
            Booking.user_id == user_id,
            Booking.seat_id == seat_id,
            Booking.status == 'CONFIRMED',
            Booking.is_deleted == False
        ).first()

        if existing_booking:
            return None, "Bạn đã đặt ghế này rồi"

        # Tạo booking
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            seat_id=seat_id,
            booking_date=datetime.now(),
            status='CONFIRMED'
        )
        session.add(booking)

        # Cập nhật trạng thái ghế
        seat.is_booked = True
        seat.updated_date = datetime.now()

        session.flush()
        return booking.id, "Đặt vé thành công"

def get_bookings_by_user(user_id):
    with session_scope() as session:
        bookings = session.query(Booking).filter(
            and_(Booking.user_id == user_id, Booking.is_deleted == False)
        ).all()

        # Serialize data while session is still active to avoid detached instance errors
        bookings_data = []
        for booking in bookings:
            booking_data = {
                'id': booking.id,
                'user_id': booking.user_id,
                'event_id': booking.event_id,
                'seat_id': booking.seat_id,
                'booking_date': booking.booking_date,
                'status': booking.status,
                'created_date': booking.created_date,
                'updated_date': booking.updated_date,
                'is_deleted': booking.is_deleted,
                # Eager load related data
                'event_name': booking.event.name if booking.event else '',
                'event_description': booking.event.description if booking.event else '',
                'event_date': booking.event.date if booking.event else None,
                'event_location': booking.event.location if booking.event else '',
                'seat_number': booking.seat.seat_number if booking.seat else '',
                'seat_price': booking.seat.price if booking.seat else 0
            }
            bookings_data.append(booking_data)

        return bookings_data

def get_booking_by_id(booking_id):
    with session_scope() as session:
        booking = session.query(Booking).filter(
            and_(Booking.id == booking_id, Booking.is_deleted == False)
        ).first()

        if not booking:
            return None

        # Serialize data while session is still active
        booking_data = {
            'id': booking.id,
            'user_id': booking.user_id,
            'event_id': booking.event_id,
            'seat_id': booking.seat_id,
            'booking_date': booking.booking_date,
            'status': booking.status,
            'created_date': booking.created_date,
            'updated_date': booking.updated_date,
            'is_deleted': booking.is_deleted,
            # Eager load related data
            'event_name': booking.event.name if booking.event else '',
            'event_description': booking.event.description if booking.event else '',
            'event_date': booking.event.date if booking.event else None,
            'event_location': booking.event.location if booking.event else '',
            'seat_number': booking.seat.seat_number if booking.seat else '',
            'seat_price': booking.seat.price if booking.seat else 0
        }

        return booking_data

def cancel_booking(booking_id):
    with session_scope() as session:
        booking = session.query(Booking).filter(Booking.id == booking_id).first()
        if booking and booking.status == 'CONFIRMED':
            # Hủy booking
            booking.status = 'CANCELLED'
            booking.updated_date = datetime.now()

            # Giải phóng ghế
            seat = session.query(Seat).filter(Seat.id == booking.seat_id).first()
            if seat:
                seat.is_booked = False
                seat.updated_date = datetime.now()

            return True, "Hủy vé thành công"
        return False, "Không thể hủy vé"

def get_all_bookings():
    with session_scope() as session:
        return session.query(Booking).filter(Booking.is_deleted == False).all()

def get_total_bookings_count():
    """Lấy tổng số vé đã đặt trong hệ thống (trừ vé đã cancel)"""
    with session_scope() as session:
        return session.query(Booking).filter(
            and_(
                Booking.status == 'CONFIRMED',
                Booking.is_deleted == False
            )
        ).count()

def get_all_bookings_with_details():
    """Lấy tất cả booking với thông tin chi tiết"""
    with session_scope() as session:
        bookings = session.query(Booking).filter(
            and_(Booking.is_deleted == False)
        ).all()

        booking_data = []
        for booking in bookings:
            # Lấy thông tin event và seat
            event = session.query(Event).filter(Event.id == booking.event_id).first()
            seat = session.query(Seat).filter(Seat.id == booking.seat_id).first()
            user = session.query(User).filter(User.id == booking.user_id).first()

            booking_data.append({
                'id': booking.id,
                'user_name': user.username if user else 'Unknown',
                'event_name': event.name if event else 'Unknown',
                'event_date': event.date.isoformat() if event and event.date else None,
                'seat_number': seat.seat_number if seat else 'Unknown',
                'seat_price': seat.price if seat else 0,
                'booking_date': booking.booking_date.isoformat() if booking.booking_date else None,
                'status': booking.status
            })

        return booking_data

# Statistics
def get_event_statistics(event_id):
    with session_scope() as session:
        total_seats = session.query(Seat).filter(
            and_(Seat.event_id == event_id, Seat.is_deleted == False)
        ).count()

        booked_seats = session.query(Seat).filter(
            and_(
                Seat.event_id == event_id,
                Seat.is_booked == True,
                Seat.is_deleted == False
            )
        ).count()

        available_seats = total_seats - booked_seats

        total_revenue = session.query(Seat).filter(
            and_(
                Seat.event_id == event_id,
                Seat.is_booked == True,
                Seat.is_deleted == False
            )
        ).with_entities(Seat.price).all()

        revenue = sum([price[0] for price in total_revenue]) if total_revenue else 0

        return {
            'total_seats': total_seats,
            'booked_seats': booked_seats,
            'available_seats': available_seats,
            'revenue': revenue
        }