import os
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .answer import ask
from .practice import flashcards, quiz, schedule
from .search import Index
from .store import Store
from .text import read_file

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 5_000_000


def load(app: FastAPI, path):
    app.state.store = Store(path)
    if not app.state.store.names():     # first run: start with the sample notes
        for f in sorted((ROOT / "notes").glob("*.md")):
            app.state.store.add(f.name, f.read_text(encoding="utf-8"))
    app.state.index = Index(app.state.store.chunks())


@asynccontextmanager
async def lifespan(app: FastAPI):
    load(app, os.getenv("STUDY_DB", ROOT / "study.db"))
    yield


app = FastAPI(title="AI Study Assistant", version="1.0.0", lifespan=lifespan)


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class Grade(BaseModel):
    card: str
    quality: int = Field(ge=0, le=5)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents")
def documents():
    return app.state.store.names()


@app.post("/documents")
async def upload(file: UploadFile = File(...)):
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Files can be up to 5 MB.")
    name = Path(file.filename or "notes.txt").name
    try:
        text = read_file(name, data)
    except Exception as e:
        raise HTTPException(400, str(e) if isinstance(e, ValueError) else "This file could not be read.") from e
    if not text.strip():
        raise HTTPException(400, "No text found. Scanned PDFs need text recognition first.")
    app.state.store.add(name, text)
    app.state.index = Index(app.state.store.chunks())
    return {"name": name, "sections": sum(c.source == name for c in app.state.index.chunks)}


@app.post("/ask")
def ask_question(body: Question):
    return ask(app.state.index, body.question)


@app.get("/quiz")
def get_quiz(n: int = 5):
    return quiz(app.state.index.chunks, max(1, min(n, 20)))


@app.get("/cards/due")
def due_cards():
    today, out = date.today(), []
    for c in flashcards(app.state.index.chunks):
        r = app.state.store.review(c["id"])
        if r.due is None or r.due <= today:
            out.append(c)
    return out


@app.post("/cards/grade")
def grade(body: Grade):
    if body.card not in {c["id"] for c in flashcards(app.state.index.chunks)}:
        raise HTTPException(404, "Unknown card.")
    r = schedule(app.state.store.review(body.card), body.quality, date.today())
    app.state.store.save(body.card, r)
    return {"next_review": r.due, "interval_days": r.interval}
