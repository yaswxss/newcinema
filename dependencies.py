from sqlalchemy.orm import Session
from fastapi import Request, HTTPException
from database import engine
from models import Users
from crud import get_user_by_id


def get_db():
    with Session(engine) as db:
        yield db

def get_current_user(request: Request, db: Session) -> Users | None:
    user_id = request.session.get("user_id")
    if user_id is None:
        return None
    return get_user_by_id(db, user_id)

def require_admin(request: Request, db: Session):
    user = get_current_user(request, db)
    if user is None:
        raise HTTPException(status_code=401, detail="Требуется вход")
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return user