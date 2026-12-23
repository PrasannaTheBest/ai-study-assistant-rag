"""Does search find the right section?  python -m evals.run"""
import csv
from pathlib import Path

from studybuddy.answer import NOT_FOUND, ask
from studybuddy.search import Index
from studybuddy.text import chunk

ROOT = Path(__file__).resolve().parent.parent
OFF_TOPIC = ["Who won the 2011 cricket world cup?", "How do I bake sourdough bread?", "What is photosynthesis?", "Best hotels near Goa beach",
             "Explain the French Revolution", "What is the boiling point of mercury?"]


def build() -> Index:
    chunks = []
    for f in sorted((ROOT / "notes").glob("*.md")):
        chunks += chunk(f.name, f.read_text(encoding="utf-8"), len(chunks))
    return Index(chunks)


def evaluate(index: Index, mode: str) -> dict:
    rows = list(csv.DictReader((ROOT / "evals" / "questions.csv").open(encoding="utf-8")))
    ranks = []
    for r in rows:
        hits = [(c.source, c.heading) for c, _ in index.search(r["question"], 4, mode)]
        want = (r["source"], r["heading"])
        ranks.append(hits.index(want) + 1 if want in hits else 0)
    n = len(rows)
    return {"questions": n, "hit@1": sum(r == 1 for r in ranks) / n, "hit@3": sum(0 < r <= 3 for r in ranks) / n,
            "mrr": sum(1 / r for r in ranks if r) / n, "missed": [r["question"] for r, k in zip(rows, ranks) if k != 1]}


if __name__ == "__main__":
    index = build()
    for mode in ("bm25", "trigram", "hybrid"):
        e = evaluate(index, mode)
        print(f"{mode:<8} hit@1 {e['hit@1']:.0%}  hit@3 {e['hit@3']:.0%}  MRR {e['mrr']:.2f}  not first: {e['missed']}")
    refused = [q for q in OFF_TOPIC if ask(index, q)["answer"] == NOT_FOUND]
    print(f"off-topic questions refused: {len(refused)}/{len(OFF_TOPIC)}")
