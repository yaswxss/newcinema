from sqlalchemy import (
    CheckConstraint, Column, ForeignKey, Integer, Text,
    REAL, DateTime, UniqueConstraint
)
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class Users(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True)
    username = Column(Text, nullable=False, unique=True)
    email = Column(Text, nullable=False, unique=True)
    password = Column(Text, nullable=False)
    role = Column(Text, nullable=False, default="user")
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (CheckConstraint("role IN ('admin', 'user')", name='check_role'),)
    bookings = relationship("Bookings", back_populates="user")


class Movies(Base):
    __tablename__ = "movies"

    movie_id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    description = Column(Text)
    duration_min = Column(Integer, nullable=False)
    genre = Column(Text, nullable=False)
    poster_url = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (CheckConstraint("duration_min > 0", name='check_duration'),)
    sessions = relationship("Sessions", back_populates="movie")


class Halls(Base):
    __tablename__ = "halls"

    hall_id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False, unique=True)
    rows_count = Column(Integer, nullable=False)
    seats_per_row = Column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("rows_count > 0", name='check_rows'),
        CheckConstraint("seats_per_row > 0", name='check_seats'),
    )
    sessions = relationship("Sessions", back_populates="hall")


class Sessions(Base):
    __tablename__ = "sessions"

    session_id = Column(Integer, primary_key=True)
    movie_id = Column(Integer, ForeignKey("movies.movie_id", ondelete="CASCADE"), nullable=False)
    hall_id = Column(Integer, ForeignKey("halls.hall_id", ondelete="CASCADE"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    price = Column(REAL, nullable=False)

    movie = relationship("Movies", back_populates="sessions")
    hall = relationship("Halls", back_populates="sessions")
    bookings = relationship("Bookings", back_populates="session")


class Bookings(Base):
    __tablename__ = "bookings"

    booking_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    session_id = Column(Integer, ForeignKey("sessions.session_id", ondelete="CASCADE"), nullable=False)
    seat_row = Column(Integer, nullable=False)
    seat_number = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("Users", back_populates="bookings")
    session = relationship("Sessions", back_populates="bookings")

    __table_args__ = (UniqueConstraint("session_id", "seat_row", "seat_number", name="unique_seat"),)