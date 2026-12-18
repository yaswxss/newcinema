from models import (
    Movies as SQL_Movie,
    Users as SQL_User,
    Halls as SQL_Hall,
    Sessions as SQL_Session,
    Bookings as SQL_Booking,
)
from schemas import Movie, User, UserRead, Hall, SessionSchema, Booking


def new_sql_movie(film: Movie):
    return SQL_Movie(
        name=film.name,
        description=film.description,
        duration_min=film.duration_min,
        genre=film.genre,
    )

def from_sql_movie(row: SQL_Movie):
    return Movie(
        movie_id=row.movie_id,
        name=row.name,
        description=row.description,
        duration_min=row.duration_min,
        genre=row.genre,
    )

def new_sql_user(user: User):
    return SQL_User(
        username=user.username,
        email=user.email,
        password=user.password,
        role=user.role,
    )

def from_sql_user(row: SQL_User) -> UserRead:
    return UserRead(
        user_id=row.user_id,
        username=row.username,
        email=row.email,
        role=row.role,
    )

def new_sql_hall(hall: Hall):
    return SQL_Hall(name=hall.name, rows_count=hall.rows_count, seats_per_row=hall.seats_per_row)

def from_sql_hall(row: SQL_Hall):
    return Hall(hall_id=row.hall_id, name=row.name, rows_count=row.rows_count, seats_per_row=row.seats_per_row)

def new_sql_session(s: SessionSchema):
    return SQL_Session(movie_id=s.movie_id, hall_id=s.hall_id, start_time=..., price=s.price)

def from_sql_session(row: SQL_Session):
    return SessionSchema(session_id=row.session_id, movie_id=row.movie_id, hall_id=row.hall_id, price=row.price)

def new_sql_booking(b: Booking):
    return SQL_Booking(user_id=b.user_id, session_id=b.session_id, seat_row=b.seat_row, seat_number=b.seat_number)

def from_sql_booking(row: SQL_Booking):
    return Booking(
        booking_id=row.booking_id,
        user_id=row.user_id,
        session_id=row.session_id,
        seat_row=row.seat_row,
        seat_number=row.seat_number,
    )