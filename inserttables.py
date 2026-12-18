from sqlalchemy import select
from sqlalchemy.orm import Session
from database import engine
from models import Base, Users, Movies, Halls, Sessions as CinemaSession, Bookings
from crud import hash_password
import datetime

Base.metadata.create_all(engine)

with Session(engine) as db:
    if db.scalars(select(Users)).first():
        print("База уже заполнена. Удалите cinema.db, чтобы начать заново.")
    else:
        user_admin = Users(username="admin", email="admin@cinema.ru", password=hash_password("05112027"), role="admin")
        user_ivan = Users(username="ivan", email="ivan@mail.ru", password=hash_password("123456"), role="user")

        movie1 = Movies(name="Интерстеллар", description="Фантастика...", duration_min=169, genre="Фантастика")
        movie2 = Movies(name="Начало", description="Вор проникает в сны...", duration_min=148, genre="Триллер")

        hall1 = Halls(name="Красный зал", rows_count=10, seats_per_row=12)
        hall2 = Halls(name="Синий зал", rows_count=8, seats_per_row=10)

        session1 = CinemaSession(movie=movie1, hall=hall1, start_time=datetime.datetime(2026, 12, 15, 18, 0), price=450.00)
        session2 = CinemaSession(movie=movie2, hall=hall2, start_time=datetime.datetime(2026, 12, 15, 19, 30), price=400.00)

        booking1 = Bookings(user=user_ivan, session=session1, seat_row=5, seat_number=7)

        db.add_all([user_admin, user_ivan, movie1, movie2, hall1, hall2, session1, session2, booking1])


        db.commit()
        print("Данные добавлены одной транзакцией!")

        print("\nСписок сеансов")
        statement = (
            select(CinemaSession.session_id, Movies.name, Halls.name, CinemaSession.start_time)
            .join(Movies, CinemaSession.movie_id == Movies.movie_id)
            .join(Halls, CinemaSession.hall_id == Halls.hall_id)
        )
        for s_id, m_name, h_name, start in db.execute(statement):
            print(f"Сеанс {s_id}: {m_name} в {h_name} ({start})")


        print("Проверка CHECK")
        try:
            bad_hall = Halls(name="Сломанный зал", rows_count=0, seats_per_row=10)
            db.add(bad_hall)
            db.commit()
        except Exception:
            db.rollback()
            print("Ошибка: Зал не сохранен (rows_count = 0)!")