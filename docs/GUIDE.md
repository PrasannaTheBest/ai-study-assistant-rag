# AI Study Assistant: study guide

For revising the project before an interview. A [PDF version](GUIDE.pdf) is next to this file.

## In one minute

General chatbots can invent answers and rarely match a syllabus. This one answers only from the student's notes, shows where the answer came from, and says so when the notes do not cover it.

**Built with:** Python, FastAPI, SQLite, BM25 + TF-IDF (from scratch), pypdf, pytest, Docker, Claude API (optional)

## How it flows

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

## The parts and how they connect

| Part | What it is |
|---|---|
| Frontend | One page with Ask, Quiz, Flashcards and Add notes. |
| Backend | FastAPI. Search, quiz and scheduling are plain Python modules. |
| Data | SQLite holds documents and review history. The search index is rebuilt in memory. |
| Connection | The page calls JSON endpoints. Uploading a file rebuilds the index straight away. |

## Read the code in this order

1. `studybuddy/search.py`: BM25, TF-IDF and rank fusion in under 70 lines
2. `studybuddy/answer.py`: refusing and citing
3. `studybuddy/practice.py`: quiz building and SM-2
4. `evals/run.py`: measuring search quality

## Basics to know

| Term | Meaning |
|---|---|
| **RAG** | Retrieval-augmented generation: search first, then answer from what was found. |
| **Chunk** | A small section of a document that can be found on its own. |
| **BM25** | Scores exact words: rare words count more, repeats count less and less. |
| **TF-IDF on trigrams** | Compares three-letter pieces, so 'dedlock' still matches 'deadlock'. |
| **Reciprocal rank fusion** | Merges rankings by position: 1 / (60 + rank). |
| **SM-2** | A spaced repetition rule: good recall means a longer gap before the next review. |

## Interview questions

**How do you know the search works?**

32 test questions with a known right section: it comes first 97% of the time and in the top three every time. The notes and questions are small and written for this project, so expect less on a full syllabus.

**Did hybrid search help?**

It beat BM25 alone (91%), but only equalled trigram search on this small set. I kept it because exact terms matter more as notes grow, and that needs a bigger test.

**How do you stop invented answers?**

Off-topic questions are refused before any model is called, the model sees only the retrieved notes, and citations that do not exist are dropped.

## Where this is used

Course platforms and company help desks use the same pattern: answer from trusted documents, with sources.

## What to improve next

- **Meaning-based search:** Add embeddings, then compare on the same questions.
- **User accounts:** Give each student separate notes and history.
- **Scanned PDFs:** Add text recognition with Tesseract.

## What to learn

- [ ] Information retrieval
- [ ] RAG
- [ ] FastAPI
- [ ] SQLite
- [ ] Evaluating a search system
