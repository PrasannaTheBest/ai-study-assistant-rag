![AI Study Assistant: Answers from your own notes, with sources, then quizzes you](docs/banner.svg)

[Study guide](docs/GUIDE.md) · [Study guide as PDF](docs/GUIDE.pdf)

[![CI](https://github.com/PrasannaTheBest/ai-study-assistant-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/PrasannaTheBest/ai-study-assistant-rag/actions/workflows/ci.yml)

General chatbots can invent answers and rarely match a syllabus. This one answers only from the student's notes, shows where the answer came from, and says so when the notes do not cover it.

![Asking a question](docs/ask.png)

## What it does

- **Ask** a question and get an answer from your own notes, with the source section.
- **Refuses** when the notes do not cover the topic, instead of guessing.
- **Forgives typos:** "dedlock conditons" still finds deadlock.
- **Quizzes** you with options taken from the same notes.
- **Flashcards** return on an SM-2 spaced repetition schedule.

## How well search works

Measured with `python -m evals.run` on 32 questions, three of them misspelled:

| Method | Right section first | In the top 3 |
|---|---|---|
| BM25 only | 91% | 94% |
| Letter trigrams only | 97% | 100% |
| **Both, fused** | **97%** | **100%** |

All 6 off-topic questions were refused. This is a small set written alongside the sample notes, so expect lower numbers on a full syllabus. It also shows that fusion has not yet beaten trigrams alone.

## How it works

```mermaid
flowchart LR
    N0["<b>Notes</b><br/>Markdown, text or PDF"]
    N1["<b>Chunk</b><br/>split by heading, about 120 words"]
    N2["<b>Index</b><br/>BM25 and letter-trigram TF-IDF"]
    N3["<b>Question</b><br/>typos corrected, off-topic refused"]
    N4["<b>Fusion</b><br/>two rankings become one"]
    N5["<b>Answer</b><br/>cited sentences, or an LLM limited to the notes"]
    N6["<b>Practice</b><br/>quiz and flashcards on an SM-2 schedule"]
    N0 --> N1 --> N2 --> N3 --> N4 --> N5 --> N6
```

- **Frontend:** One page with Ask, Quiz, Flashcards and Add notes.
- **Backend:** FastAPI. Search, quiz and scheduling are plain Python modules.
- **Data:** SQLite holds documents and review history. The search index is rebuilt in memory.
- **Connection:** The page calls JSON endpoints. Uploading a file rebuilds the index straight away.

## Run it

```bash
pip install -r requirements.txt
uvicorn studybuddy.api:app --reload    # http://localhost:8000
python -m pytest
```

Sample notes on databases, operating systems and networks are loaded the first time. Add your own `.md`, `.txt` or `.pdf` on the page. It works without an API key. Set `ANTHROPIC_API_KEY` and Claude writes the answers, limited to the notes that were found.

## Limits

One shared set of notes, with no accounts. Search matches words and spelling, not meaning. Cards are made from sentences such as "X is a ...", so notes without definitions give few cards.

## License

[MIT](LICENSE)
