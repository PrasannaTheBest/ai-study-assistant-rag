"""Flashcards, quiz questions and the SM-2 review schedule."""
import random
import re
from dataclasses import dataclass
from datetime import date, timedelta

from .text import Chunk, sentences

DEFINITION = re.compile(r"^(?:(?:An?|The)\s+)?([\w+# -]{2,40}?)\s+(is(?= (?:an?|any|the)\b)|are(?= the\b)|means|refers to)\s+(.{15,})$")
VAGUE = {"it", "this", "that", "these", "those", "they", "there", "he", "she", "one", "which", "here"}


def flashcards(chunks: list[Chunk]) -> list[dict]:
    """Turn definition sentences ('A primary key is ...') into cards."""
    cards, seen = [], set()
    for c in chunks:
        for s in sentences(c.text):
            m = DEFINITION.match(s)
            if not m:
                continue
            term = m.group(1).strip()
            if term.lower() in seen or term.split()[0].lower() in VAGUE or len(term.split()) > 4:
                continue
            seen.add(term.lower())
            cards.append({"id": f"{c.source}:{term.lower()}", "front": f"What {'are' if m.group(2) == 'are' else 'is'} {term[0].lower() + term[1:] if term[1:2].islower() else term}?",
                          "back": s, "term": term, "source": c.source, "heading": c.heading})
    return cards


def quiz(chunks: list[Chunk], n: int = 5, seed: int | None = None) -> list[dict]:
    """Hide the term in its definition. Wrong options are other terms, from the same notes first."""
    rng, cards = random.Random(seed), flashcards(chunks)
    if len(cards) < 4:
        return []
    out = []
    for card in rng.sample(cards, min(n, len(cards))):
        others = [c for c in cards if c["term"].lower() not in card["back"].lower()]
        near = [c["term"] for c in others if c["source"] == card["source"]]
        far = [c["term"] for c in others if c["source"] != card["source"]]
        rng.shuffle(near), rng.shuffle(far)
        wrong = (near + far)[:3]
        if len(wrong) < 3:
            continue
        options = [card["term"], *wrong]
        rng.shuffle(options)
        out.append({"question": re.sub(re.escape(card["term"]), "_____", card["back"], flags=re.I), "options": options,
                    "answer": options.index(card["term"]), "explanation": card["back"], "source": card["source"]})
    return out


@dataclass
class Review:
    repetitions: int = 0
    interval: int = 0          # days
    ease: float = 2.5
    due: date | None = None


def schedule(r: Review, quality: int, today: date) -> Review:
    """SM-2 (Wozniak, 1987). quality: 0 = forgot completely, 5 = perfect recall."""
    if not 0 <= quality <= 5:
        raise ValueError("quality must be 0 to 5")
    ease = max(1.3, r.ease + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if quality < 3:
        return Review(0, 1, ease, today + timedelta(days=1))
    interval = 1 if r.repetitions == 0 else 6 if r.repetitions == 1 else round(r.interval * r.ease)
    return Review(r.repetitions + 1, interval, ease, today + timedelta(days=interval))
