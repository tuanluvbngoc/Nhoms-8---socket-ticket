from sqlalchemy import *
from sqlalchemy.orm import relationship
from service.dbhelper import Base

class User(Base):
    __tablename__ = 'tbl_user'

    id = Column(Integer, primary_key=True)
    username = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)

    created_date = Column(DateTime, default=func.now())
    updated_date = Column(DateTime, default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, default=False, nullable=False)

    bookings = relationship("Booking", back_populates="user")

    def __repr__(self):
        # return f"User(id={self.id}, username='{self.username}', role='{self.role}')"

        return (
            f"User(id={self.id}, "
            f"username='{self.username}', "
            f"password='{self.password}', "
            f"role='{self.role}', "
            f"created_date='{self.created_date}', "
            f"updated_date='{self.updated_date}', "
            f"is_deleted={self.is_deleted})"
        )

class Event(Base):
    __tablename__ = 'tbl_event'

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    date = Column(DateTime, nullable=False)
    location = Column(String(255))

    created_date = Column(DateTime, default=func.now())
    updated_date = Column(DateTime, default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, default=False, nullable=False)

    seats = relationship("Seat", back_populates="event")
    bookings = relationship("Booking", back_populates="event")

    def __repr__(self):
        return f"Event(id={self.id}, name='{self.name}', date='{self.date}')"

class Booking(Base):
    __tablename__ = 'tbl_booking'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('tbl_user.id'), nullable=False)
    event_id = Column(Integer, ForeignKey('tbl_event.id'), nullable=False)
    seat_id = Column(Integer, ForeignKey('tbl_seat.id'), nullable=False)
    booking_date = Column(DateTime, default=func.now())
    status = Column(String(50), default='CONFIRMED')

    created_date = Column(DateTime, default=func.now())
    updated_date = Column(DateTime, default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")
    seat = relationship("Seat", back_populates="booking")

    def __repr__(self):
        return f"Booking(id={self.id}, user_id={self.user_id}, event_id={self.event_id}, seat_id={self.seat_id}, status={self.status})"



class Seat(Base):
    __tablename__ = 'tbl_seat'

    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('tbl_event.id'), nullable=False)
    seat_number = Column(String(20), nullable=False)
    is_booked = Column(Boolean, default=False)
    price = Column(Float, nullable=False)

    created_date = Column(DateTime, default=func.now())
    updated_date = Column(DateTime, default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, default=False, nullable=False)

    event = relationship("Event", back_populates="seats")
    booking = relationship("Booking", back_populates="seat", uselist=False)

    def __repr__(self):
        return f"Seat(id={self.id}, seat_number='{self.seat_number}', booked={self.is_booked})"