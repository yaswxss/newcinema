import pytest
from pydantic import ValidationError

from schemas import Movie, User, Booking


def test_duration_from_keyboard_becomes_integer():
    film = Movie(name="Интерстеллар", duration_min="169", genre="Фантастика")
    assert film.duration_min == 169


def test_zero_duration_is_rejected():
    with pytest.raises(ValidationError):
        Movie(name="Интерстеллар", duration_min=0, genre="Фантастика")


def test_assignment_validation_keeps_old_value():
    film = Movie(name="Интерстеллар", duration_min=90, genre="Фантастика")
    with pytest.raises(ValidationError):
        film.duration_min = "долго"
    assert film.duration_min == 90


def test_short_password_is_rejected():
    with pytest.raises(ValidationError):
        User(username="ivan", email="ivan@mail.ru", password="123")


def test_booking_with_zero_seat_is_rejected():
    with pytest.raises(ValidationError):
        Booking(user_id=1, session_id=1, seat_row=0, seat_number=5)