import sqlite3
conn = sqlite3.connect('cinema.db')
cursor =  conn.cursor()
cursor.executescript("""
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS movies;
DROP TABLE IF EXISTS halls;
DROP TABLE IF EXISTS sessions;
DROP TABLE IF EXISTS bookings;
""")
cursor.execute("""CREATE TABLE IF NOT EXISTS users (
user_id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT NOT NULL UNIQUE,
email TEXT NOT NULL UNIQUE,
password TEXT NOT NULL,
role TEXT NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
CHECK (role IN ('admin', 'user'))
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS movies (
movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT NOT NULL,
description TEXT,
duration_min INTEGER NOT NULL,
genre TEXT NOT NULL,
poster_url TEXT,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS halls (
hall_id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT NOT NULL UNIQUE,
rows_count INTEGER NOT NULL,
seats_per_row INTEGER NOT NULL
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS sessions (
session_id INTEGER PRIMARY KEY AUTOINCREMENT,
movie_id INTEGER NOT NULL,
hall_id INTEGER NOT NULL,
start_time TIMESTAMP NOT NULL,
price REAL NOT NULL,
FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
FOREIGN KEY (hall_id) REFERENCES halls(hall_id) ON DELETE CASCADE
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS bookings (
booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
user_id INTEGER NOT NULL,
session_id INTEGER NOT NULL,
seat_row INTEGER NOT NULL,
seat_number INTEGER NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE,
UNIQUE(session_id, seat_row, seat_number)
)""")

conn.commit()
cursor.executemany("INSERT INTO users(username, email, password, role) VALUES (?, ?, ?, ?)",
                   [('admin', 'admin@cinema.ru', '05112027', 'admin'),
                    ('ivan', 'ivan@mail.ru', '123456', 'user'),
                    ('vasya', 'vasya@mail.ru', 'vasya2233', 'user')])

cursor.executemany("INSERT INTO movies(name, description, duration_min, genre, poster_url) VALUES (?, ?, ?, ?, ?)",
                   [('Интерстеллар', 'Фантастика о путешествии через червоточину ради спасения человечества.', 169, 'Фантастика', '/static/posters/interstellar.jpg'),
    ('Начало', 'Вор проникает в сны людей, чтобы украсть секреты и внедрить идеи.', 148, 'Триллер', '/static/posters/inception.jpg'),
    ('Джентльмены', 'Криминальная комедия о британском наркобизнесе.', 113, 'Комедия', '/static/posters/gentlemen.jpg')])

cursor.executemany("INSERT INTO halls(name, rows_count, seats_per_row) VALUES (?, ?, ?)",
                   [('Красный зал', 10, 12),
                    ('Синий зал', 8, 10),
                    ('Большой зал', 20, 40)])

cursor.executemany("INSERT INTO sessions(movie_id, hall_id, start_time, price) VALUES (?, ?, ?, ?)",
                   [(1, 1, '2026-12-15 18:00:00', 450.00),
                    (2, 2, '2026-12-15 19:30:00', 400.00)])

cursor.executemany("INSERT INTO bookings(user_id, session_id, seat_row, seat_number) VALUES (?, ?, ?, ?)",
                   [(2, 1, 5, 7),
                    (3, 2, 3, 4)])

conn.commit()
cursor.execute("SELECT movie_id, name, description FROM movies")
rows = cursor.fetchall()
print(rows)