"""Two rankers written from scratch, fused into one list.

BM25 rewards rare exact terms. TF-IDF cosine over character trigrams tolerates typos.
Reciprocal rank fusion combines them using positions only, because their scores are not comparable.
"""
import difflib
import math
from collections import Counter

from .text import Chunk, tokens


def trigrams(text: str) -> Counter:
    return Counter(f" {t} "[i:i + 3] for t in tokens(text) for i in range(len(t)))


class Index:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        full = [f"{c.heading} {c.heading} {c.text}" for c in chunks]     # headings count double
        self.terms = [Counter(tokens(t)) for t in full]
        self.length = [sum(t.values()) for t in self.terms]
        self.mean_length = sum(self.length) / max(1, len(chunks))
        self.df = Counter(t for d in self.terms for t in d)
        grams = [trigrams(t) for t in full]
        self.gram_df = Counter(g for d in grams for g in d)
        self.vectors = [self._vector(g) for g in grams]

    def _vector(self, grams: Counter) -> dict[str, float]:
        n = len(self.chunks)
        v = {g: (1 + math.log(c)) * math.log((1 + n) / (1 + self.gram_df[g])) for g, c in grams.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {g: x / norm for g, x in v.items()}

    def bm25(self, query: str) -> list[float]:
        n, scores = len(self.chunks), [0.0] * len(self.chunks)
        for t in set(tokens(query)):
            if not self.df[t]:
                continue
            idf = math.log(1 + (n - self.df[t] + 0.5) / (self.df[t] + 0.5))
            for i, d in enumerate(self.terms):
                if d[t]:
                    scores[i] += idf * d[t] * (self.k1 + 1) / (d[t] + self.k1 * (1 - self.b + self.b * self.length[i] / self.mean_length))
        return scores

    def cosine(self, query: str) -> list[float]:
        q = self._vector(trigrams(query))
        return [sum(w * d.get(g, 0.0) for g, w in q.items()) for d in self.vectors]

    def search(self, query: str, k: int = 4, mode: str = "hybrid") -> list[tuple[Chunk, float]]:
        lists = {"bm25": [self.bm25(query)], "trigram": [self.cosine(query)]}.get(mode) or [self.bm25(query), self.cosine(query)]
        fused: Counter = Counter()
        for scores in lists:
            ranked = sorted((i for i, s in enumerate(scores) if s > 0), key=lambda i: -scores[i])
            for rank, i in enumerate(ranked[:30]):
                fused[i] += 1 / (60 + rank)
        return [(self.chunks[i], round(s, 5)) for i, s in fused.most_common(k)]

    def correct(self, query: str) -> list[str | None]:
        """The question's words as the notes spell them. None marks a word the notes never use."""
        out = []
        for w in dict.fromkeys(tokens(query)):
            close = [] if self.df[w] or len(w) < 5 else difflib.get_close_matches(w, list(self.df), 1, 0.82)
            out.append(w if self.df[w] else close[0] if close else None)
        return out
