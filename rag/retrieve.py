"""BM25 over the synthetic manuals. This is not a hosted embedding model."""

from __future__ import annotations

import math
import re
from collections import defaultdict

from services.models import Chunk

_TOKEN = re.compile(r"[a-z0-9]+")
_K1 = 1.5
_B = 0.75


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


class Index:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self._tf: list[dict[str, int]] = []
        self._length: list[int] = []
        df: dict[str, int] = defaultdict(int)
        for chunk in chunks:
            counts: dict[str, int] = defaultdict(int)
            tokens = tokenize(f"{chunk.section} {chunk.title} {chunk.text}")
            for token in tokens:
                counts[token] += 1
            self._tf.append(dict(counts))
            self._length.append(len(tokens))
            for token in counts:
                df[token] += 1
        self._df = dict(df)
        self._avg = (sum(self._length) / len(self._length)) if self._length else 0.0

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        if not self.chunks or self._avg <= 0:
            return []
        terms = tokenize(query)
        scored: list[tuple[Chunk, float]] = []
        total = len(self.chunks)
        for index, chunk in enumerate(self.chunks):
            score = 0.0
            length = self._length[index]
            counts = self._tf[index]
            for term in terms:
                freq = counts.get(term, 0)
                if freq == 0:
                    continue
                doc_freq = self._df.get(term, 0)
                idf = math.log(1.0 + (total - doc_freq + 0.5) / (doc_freq + 0.5))
                denom = freq + _K1 * (1.0 - _B + _B * length / self._avg)
                score += idf * (freq * (_K1 + 1.0)) / denom
            if score > 0:
                scored.append((chunk, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:k]


class Corpus:
    def __init__(self, chunks: list[Chunk]) -> None:
        grouped: dict[str, list[Chunk]] = defaultdict(list)
        for chunk in chunks:
            grouped[chunk.version].append(chunk)
        self.indexes = {version: Index(items) for version, items in grouped.items()}

    def versions(self) -> list[str]:
        return sorted(self.indexes)

    def search(self, query: str, version: str, k: int = 3) -> list[tuple[Chunk, float]]:
        index = self.indexes.get(version)
        if index is None:
            return []
        return index.search(query, k)
