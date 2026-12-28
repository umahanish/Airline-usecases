"""The retrieval layer: indexed policy documents with revision dates, so an answer can say which
revision it used. BM25 keyword search over sections, in memory.

Why not a vector database here: 4 short documents fit in memory, and BM25 is easy to explain and
test. When the corpus grows to thousands of manuals and contracts, move to a managed search with
vectors and document-level access control (OpenSearch, Azure AI Search, Vertex AI Search); the
interface below stays the same (architecture.md, ADR-04).
"""

from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass

WORD = re.compile(r"[a-z0-9]+")
STOP = set("a an and are as at be by can do for from has have how i if in is it my of on or our the to we what when with you your".split())


@dataclass
class Section:
    doc_id: str      # file#section, used as the citation
    title: str
    revision: str
    text: str


def words(text: str) -> list[str]:
    return [w for w in WORD.findall(text.lower()) if w not in STOP]


def load(folder: str) -> list[Section]:
    sections: list[Section] = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            text = fh.read()
        revision = (re.search(r"^Revision: (.+)$", text, re.MULTILINE) or [None, "unknown"])[1]
        for part in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
            title, _, body = part.partition("\n")
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            sections.append(Section(f"{name[:-3]}#{slug}", title.strip(), revision.strip(), body.strip()))
    return sections


class Index:
    def __init__(self, sections: list[Section], k1: float = 1.4, b: float = 0.75) -> None:
        self.sections = sections
        self.docs = [words(s.title + " " + s.text) for s in sections]
        self.avg = sum(map(len, self.docs)) / max(1, len(self.docs))
        self.k1, self.b = k1, b
        self.df: dict[str, int] = {}
        for d in self.docs:
            for w in set(d):
                self.df[w] = self.df.get(w, 0) + 1

    def search(self, query: str, top: int = 3) -> list[tuple[float, Section]]:
        q, n = words(query), len(self.docs)
        scored = []
        for d, s in zip(self.docs, self.sections):
            score = 0.0
            for w in q:
                tf = d.count(w)
                if tf:
                    idf = math.log(1 + (n - self.df[w] + 0.5) / (self.df[w] + 0.5))
                    score += idf * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * len(d) / self.avg))
            if score > 0:
                scored.append((round(score, 3), s))
        return sorted(scored, key=lambda x: -x[0])[:top]
