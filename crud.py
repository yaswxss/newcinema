import hashlib
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import Users, Movies, Halls, Sessions, Bookings


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, password_hash: str) -> bool:
    return hash_password(password) == password_hash

def get_user_by_username(db: Session, username: str) -> Users | None:
    return db.scalar(select(Users).where(Users.username == username))

def get_user_by_id(db: Session, user_id: int) -> Users | None:
    return db.get(Users, user_id)

def create_user(db: Session, username: str, email: str, password: str) -> Users:
    user = Users(
        username=username,
        email=email,
        password=hash_password(password),
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_all_movies(db: Session) -> list[Movies]:
    return db.scalars(select(Movies)).all()

def get_movie_by_id(db: Session, movie_id: int) -> Movies | None:
    return db.get(Movies, movie_id)

def create_movie(db: Session, name: str, description: str | None,
                 duration_min: int, genre: str,
                 poster_url: str | None = None) -> Movies:
    movie = Movies(
        name=name,
        description=description,
        duration_min=duration_min,
        genre=genre,
        poster_url=poster_url,
    )
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie

ALLOWED_MOVIE_FIELDS = {"name", "description", "duration_min", "genre", "poster_url"}

def update_movie(db: Session, movie_id: int, **kwargs) -> Movies | None:
    movie = db.get(Movies, movie_id)
    if not movie:
        return None

    for key, value in kwargs.items():
        if key in ALLOWED_MOVIE_FIELDS:
            setattr(movie, key, value)

    db.commit()
    db.refresh(movie)
    return movie

def delete_movie(db: Session, movie_id: int) -> bool:
    movie = db.get(Movies, movie_id)
    if movie:
        db.delete(movie)
        db.commit()
        return True
    return False

def get_sessions_by_movie(db: Session, movie_id: int) -> list[Sessions]:
    return db.scalars(select(Sessions).where(Sessions.movie_id == movie_id)).all()

def get_session_by_id(db: Session, session_id: int) -> Sessions | None:
    return db.get(Sessions, session_id)

def is_seat_taken(db: Session, session_id: int, seat_row: int, seat_number: int) -> bool:
    existing = db.scalar(
        select(Bookings).where(
            Bookings.session_id == session_id,
            Bookings.seat_row == seat_row,
            Bookings.seat_number == seat_number,
        )
    )
    return existing is not None

def create_booking(db: Session, user_id: int, session_id: int,
                   seat_row: int, seat_number: int) -> Bookings | None:
    if is_seat_taken(db, session_id, seat_row, seat_number):
        return None
    booking = Bookings(
        user_id=user_id,
        session_id=session_id,
        seat_row=seat_row,
        seat_number=seat_number,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

def get_user_bookings(db: Session, user_id: int) -> list[Bookings]:
    return db.scalars(select(Bookings).where(Bookings.user_id == user_id)).all()