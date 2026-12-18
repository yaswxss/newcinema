from fastapi import FastAPI, Request, Depends, Form, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
import csv, io

from database import init_db
from crud import (
    get_user_by_username, get_all_movies, get_movie_by_id,
    create_movie, update_movie, delete_movie,
    get_sessions_by_movie, get_session_by_id,
    create_booking, is_seat_taken, verify_password, create_user,
)
from dependencies import get_db, get_current_user, require_admin
from schemas import Movie as MovieSchema

app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key="super-secret-key-cinema")

init_db()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})
    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context={"error": exc.detail, "code": exc.status_code},
        status_code=exc.status_code,
    )


@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    movies = get_all_movies(db)
    return templates.TemplateResponse(
        request=request, name="index.html", context={"movies": movies, "user": user}
    )


@app.get("/movies/{movie_id}", response_class=HTMLResponse)
def movie_card(movie_id: int, request: Request, db: Session = Depends(get_db)):
    movie = get_movie_by_id(db, movie_id)
    if movie is None:
        raise HTTPException(404, "Фильм не найден")
    sessions = get_sessions_by_movie(db, movie_id)
    user = get_current_user(request, db)
    return templates.TemplateResponse(
        request=request,
        name="movie.html",
        context={"movie": movie, "sessions": sessions, "user": user},
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={})


@app.post("/login")
def login_user(request: Request, username: str = Form(...), password: str = Form(...),
               db: Session = Depends(get_db)):
    user = get_user_by_username(db, username)
    if user is None or not verify_password(password, user.password):
        return templates.TemplateResponse(
            request=request, name="login.html", context={"error": "Неверный логин или пароль"}
        )
    request.session["user_id"] = user.user_id
    return RedirectResponse(url="/", status_code=303)


@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html", context={})


@app.post("/register")
def register_user(request: Request, username: str = Form(...), email: str = Form(...),
                  password: str = Form(...), db: Session = Depends(get_db)):
    if get_user_by_username(db, username) is not None:
        return templates.TemplateResponse(
            request=request, name="register.html", context={"error": "Логин уже занят"}
        )
    user = create_user(db, username, email, password)
    request.session["user_id"] = user.user_id
    return RedirectResponse(url="/", status_code=303)


@app.post("/api/book")
def book_seat(request: Request, session_id: int = Form(...), seat_row: int = Form(...),
              seat_number: int = Form(...), db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if user is None:
        return JSONResponse(status_code=401, content={"error": "Сначала войдите"})

    sess = get_session_by_id(db, session_id)
    if sess is None:
        return JSONResponse(status_code=404, content={"error": "Сеанс не найден"})

    hall = sess.hall
    if seat_row < 1 or seat_row > hall.rows_count or seat_number < 1 or seat_number > hall.seats_per_row:
        return JSONResponse(status_code=400, content={"error": "Такого места нет в зале"})

    if is_seat_taken(db, session_id, seat_row, seat_number):
        return JSONResponse(status_code=400, content={"error": "Место занято"})

    create_booking(db, user.user_id, session_id, seat_row, seat_number)
    return JSONResponse(content={"success": "Место забронировано!"})


@app.get("/admin/movies", response_class=HTMLResponse)
def admin_movies(request: Request, db: Session = Depends(get_db)):
    admin = require_admin(request, db)
    movies = get_all_movies(db)
    return templates.TemplateResponse(
        request=request, name="admin_movies.html",
        context={"movies": movies, "user": admin},
    )


@app.post("/admin/movies/create")
def admin_create(request: Request, name: str = Form(...), description: str = Form(""),
                 duration_min: int = Form(...), genre: str = Form(...),
                 db: Session = Depends(get_db)):
    require_admin(request, db)
    try:
        MovieSchema(name=name, description=description, duration_min=duration_min, genre=genre)
    except Exception:
        raise HTTPException(400, "Некорректные данные фильма")
    create_movie(db, name, description, duration_min, genre)
    return RedirectResponse(url="/admin/movies", status_code=303)


@app.get("/admin/movies/{movie_id}/edit", response_class=HTMLResponse)
def admin_edit_page(movie_id: int, request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)
    movie = get_movie_by_id(db, movie_id)
    if movie is None:
        raise HTTPException(404, "Фильм не найден")
    return templates.TemplateResponse(
        request=request,
        name="edit_movie.html",
        context={"movie": movie, "user": get_current_user(request, db)},
    )


@app.post("/admin/movies/{movie_id}/edit")
def admin_edit_save(movie_id: int, request: Request,
                    name: str = Form(...), description: str = Form(""),
                    duration_min: int = Form(...), genre: str = Form(...),
                    db: Session = Depends(get_db)):
    require_admin(request, db)
    try:
        MovieSchema(name=name, description=description, duration_min=duration_min, genre=genre)
    except Exception:
        raise HTTPException(400, "Некорректные данные фильма")
    update_movie(db, movie_id, name=name, description=description,
                 duration_min=duration_min, genre=genre)
    return RedirectResponse(url="/admin/movies", status_code=303)


@app.post("/admin/movies/{movie_id}/delete")
def admin_delete(movie_id: int, request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)
    delete_movie(db, movie_id)
    return RedirectResponse(url="/admin/movies", status_code=303)


@app.post("/admin/upload")
async def admin_upload(request: Request, file: UploadFile = File(...),
                       db: Session = Depends(get_db)):
    require_admin(request, db)
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Нужен CSV-файл")
    content = await file.read()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8")))
    for row in reader:
        if row.get("name") and row.get("duration_min"):
            create_movie(db, row["name"], row.get("description", ""),
                         int(row["duration_min"]), row.get("genre", "Неизвестно"))
    return RedirectResponse(url="/admin/movies", status_code=303)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)