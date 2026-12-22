import sqlite3
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field, HttpUrl

from database import get_db, init_db
from shortener import generate_code

BASE_URL = "http://localhost:8000"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="URL Shortener", lifespan=lifespan)


class ShortenRequest(BaseModel):
    url: HttpUrl
    custom_code: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{3,20}$")


class ShortenResponse(BaseModel):
    code: str
    short_url: str
    url: str


def save_link(db: sqlite3.Connection, code: str, url: str) -> bool:
    try:
        db.execute("INSERT INTO links (code, url) VALUES (?, ?)", (code, url))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False


@app.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten(payload: ShortenRequest, db: sqlite3.Connection = Depends(get_db)):
    url = str(payload.url)
    if payload.custom_code:
        code = payload.custom_code
        if not save_link(db, code, url):
            raise HTTPException(status_code=409, detail="That code is already taken")
    else:
        for _ in range(5):
            code = generate_code()
            if save_link(db, code, url):
                break
        else:
            raise HTTPException(status_code=500, detail="Could not create a unique code")
    return ShortenResponse(code=code, short_url=f"{BASE_URL}/{code}", url=url)


@app.get("/stats/{code}")
def stats(code: str, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute(
        "SELECT code, url, clicks, created_at FROM links WHERE code = ?", (code,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return dict(row)


@app.get("/{code}")
def redirect(code: str, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT url FROM links WHERE code = ?", (code,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    db.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
    db.commit()
    return RedirectResponse(url=row["url"])
