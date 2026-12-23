from datetime import date

import pytest
from fastapi.testclient import TestClient

from evals.run import build, evaluate
from studybuddy.answer import NOT_FOUND, ask
from studybuddy.api import app
from studybuddy.practice import Review, flashcards, quiz, schedule
from studybuddy.text import chunk, tokens


@pytest.fixture(scope="module")
def index():
    return build()


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDY_DB", str(tmp_path / "t.db"))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with TestClient(app) as c:
        yield c


def test_related_words_share_a_stem():
    assert len(set(tokens("index indexes indexed indexing"))) == 1


def test_chunks_keep_headings_and_lose_nothing():
    text = "# A\nfirst part here\n\n## B\n" + "\n\n".join(f"word{i} " * 50 for i in range(4))
    parts = chunk("x.md", text)
    assert parts[0].heading == "A" and {c.heading for c in parts[1:]} == {"B"} and len(parts) == 3
    assert all(f"word{i}" in " ".join(c.text for c in parts) for i in range(4))


def test_search_quality_does_not_regress(index):
    assert evaluate(index, "hybrid")["hit@3"] >= 0.9


def test_answer_cites_its_source(index, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = ask(index, "What are the four conditions for deadlock?")
    assert "circular wait" in r["answer"] and r["sources"][0]["heading"] == "Deadlock"


def test_unknown_topic_is_refused(index):
    assert ask(index, "Who won the 2011 cricket world cup?")["answer"] == NOT_FOUND


def test_quiz_is_fair(index):
    for q in quiz(index.chunks, 10, seed=1):
        right = q["options"][q["answer"]]
        assert len(set(q["options"])) == 4
        assert right.lower() not in q["question"].lower() and right.lower() in q["explanation"].lower()


def test_sm2_intervals_grow_then_reset():
    day, r = date(2026, 1, 1), Review()
    seen = []
    for _ in range(4):
        r = schedule(r, 5, day)
        seen.append(r.interval)
    assert seen[:2] == [1, 6] and seen[3] > seen[2] > 6
    assert schedule(r, 1, day).interval == 1
    assert schedule(Review(ease=1.3), 0, day).ease == 1.3


def test_upload_ask_and_grade(client):
    note = b"# Biology\n\nMitosis is a type of cell division that makes two identical cells."
    assert client.post("/documents", files={"file": ("../bio.md", note)}).json()["name"] == "bio.md"
    assert "identical" in client.post("/ask", json={"question": "What is mitosis?"}).json()["answer"]
    card = next(c for c in client.get("/cards/due").json() if c["source"] == "bio.md")
    assert client.post("/cards/grade", json={"card": card["id"], "quality": 5}).json()["interval_days"] == 1
    assert card["id"] not in {c["id"] for c in client.get("/cards/due").json()}


def test_bad_uploads(client):
    assert client.post("/documents", files={"file": ("a.exe", b"x")}).status_code == 400
    assert client.post("/documents", files={"file": ("a.pdf", b"not a pdf")}).status_code == 400


def test_card_terms_keep_their_first_letter(index):
    terms = {c["term"] for c in flashcards(index.chunks)}
    assert {"Atomicity", "Aging", "primary key"} <= terms


def test_misspelled_question_is_still_answered(index):
    assert "circular wait" in ask(index, "dedlock conditons")["answer"]
