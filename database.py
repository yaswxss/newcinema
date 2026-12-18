from sqlalchemy import create_engine, event

DATABASE_URL = "postgresql+psycopg://postgres:051107yasmin@localhost:5432/cinema"
#DATABASE_URL = "sqlite:///cinema.db"

engine = create_engine(DATABASE_URL, echo=False)

def set_sqlite_pragma(connection, record):
    connection.execute("PRAGMA foreign_keys=ON").close()

if engine.dialect.name == "sqlite":
    event.listen(engine, "connect", set_sqlite_pragma)

def init_db():
    from models import Base
    Base.metadata.create_all(engine)