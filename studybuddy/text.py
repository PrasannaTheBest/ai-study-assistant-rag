"""Reading, splitting and tokenising notes."""
import io
import re
from dataclasses import dataclass

STOP = set("a an and are as at be been but by can could did do does for from had has have how i if in into is it its may me my of on or our should so such than that the their them then there these they this those to was we were what when where which while who why will with would you your about also between each explain describe define tell give".split())


@dataclass(frozen=True)
class Chunk:
    id: int
    source: str
    heading: str
    text: str


def read_file(name: str, data: bytes) -> str:
    if name.lower().endswith(".pdf"):
        from pypdf import PdfReader

        return "\n\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if name.lower().endswith((".md", ".txt")):
        return data.decode("utf-8", errors="replace")
    raise ValueError("Use a .md, .txt or .pdf file.")


def stem(word: str) -> str:
    """A light stemmer, so 'indexes', 'indexed' and 'indexing' all match 'index'."""
    for suffix in ("ization", "isation", "ations", "ation", "ingly", "ing", "edly", "ies", "ed", "es", "ly", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3 and not word.endswith("ss"):
            word = word[: -len(suffix)] + ("y" if suffix == "ies" else "")
            break
    if len(word) > 4 and word[-1] == word[-2] and word[-1] not in "ls":
        word = word[:-1]
    return word[:-1] if len(word) > 4 and word.endswith("e") else word


def tokens(text: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[a-z0-9+#]+", text.lower()) if w not in STOP]


def sentences(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", re.sub(r"^\s*[-*]\s+", "", text, flags=re.M)).strip()
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", flat) if len(s.split()) >= 4]


def chunk(source: str, text: str, first_id: int = 0, size: int = 120) -> list[Chunk]:
    """Split by heading, then pack paragraphs up to about `size` words. The heading stays with its text."""
    out, heading = [], source
    buffer: list[str] = []

    def flush():
        if buffer:
            out.append(Chunk(first_id + len(out), source, heading, "\n".join(buffer)))
            buffer.clear()

    for block in re.split(r"\n\s*\n", text):
        lines = block.strip().splitlines()
        while lines and (m := re.match(r"#{1,6}\s+(.*)", lines[0])):
            flush()
            heading = m.group(1).strip()
            lines = lines[1:]
        body = "\n".join(lines).strip()
        if not body:
            continue
        if buffer and sum(len(b.split()) for b in buffer) + len(body.split()) > size:
            flush()
        buffer.append(body)
    flush()
    return out
