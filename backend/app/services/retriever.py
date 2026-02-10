from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import CHUNK_OVERLAP, CHUNK_SIZE, INDEX_FILE, TOP_K


@dataclass
class Chunk:
    chunk_id: str
    url: str
    title: str
    text: str


class Retriever:
    def __init__(self, index_file: Path = INDEX_FILE) -> None:
        self.index_file = index_file
        self.chunks: list[Chunk] = []
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = None
        if index_file.exists():
            self.load()

    def build_index(self, pages: list[dict[str, str]]) -> int:
        chunks: list[Chunk] = []
        for page in pages:
            for idx, chunk_text in enumerate(self._chunk(page["text"])):
                chunks.append(
                    Chunk(
                        chunk_id=f"{page['url']}#{idx}",
                        url=page["url"],
                        title=page["title"],
                        text=chunk_text,
                    )
                )

        self.chunks = chunks
        if self.chunks:
            self.matrix = self.vectorizer.fit_transform([c.text for c in chunks])
        else:
            self.matrix = None
        self.save()
        return len(self.chunks)

    def search(self, question: str, top_k: int = TOP_K) -> list[tuple[Chunk, float]]:
        if not self.chunks or self.matrix is None:
            return []
        question_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(question_vec, self.matrix).flatten()
        order = scores.argsort()[::-1][:top_k]
        results: list[tuple[Chunk, float]] = []
        for i in order:
            score = float(scores[i])
            if score <= 0.01:
                continue
            results.append((self.chunks[int(i)], score))
        return results

    def compose_answer(self, question: str) -> dict:
        matches = self.search(question)
        if not matches:
            return {
                "answer": "I could not find an answer in the approved college website content.",
                "confidence": 0.0,
                "sources": [],
                "grounded": False,
            }

        best_texts = [m[0].text for m in matches]
        summary = self._best_sentences(question, best_texts)
        answer = " ".join(summary)[:900]
        confidence = round(sum(score for _, score in matches) / len(matches), 3)

        return {
            "answer": answer,
            "confidence": confidence,
            "sources": [
                {
                    "url": chunk.url,
                    "title": chunk.title,
                    "snippet": chunk.text[:220],
                    "score": round(score, 3),
                }
                for chunk, score in matches
            ],
            "grounded": True,
        }

    def save(self) -> None:
        payload = [asdict(c) for c in self.chunks]
        self.index_file.parent.mkdir(parents=True, exist_ok=True)
        self.index_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> None:
        payload = json.loads(self.index_file.read_text(encoding="utf-8"))
        self.chunks = [Chunk(**item) for item in payload]
        if self.chunks:
            self.matrix = self.vectorizer.fit_transform([c.text for c in self.chunks])

    def _chunk(self, text: str) -> list[str]:
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) <= CHUNK_SIZE:
            return [text]

        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = start + CHUNK_SIZE
            chunks.append(text[start:end])
            if end >= len(text):
                break
            start = end - CHUNK_OVERLAP
        return chunks

    def _best_sentences(self, question: str, passages: list[str]) -> list[str]:
        q_terms = {w.lower() for w in re.findall(r"\w+", question) if len(w) > 2}
        sentences: list[tuple[str, int]] = []
        for passage in passages:
            for sentence in re.split(r"(?<=[.!?])\s+", passage):
                words = {w.lower() for w in re.findall(r"\w+", sentence)}
                score = len(words & q_terms)
                if score > 0:
                    sentences.append((sentence, score))
        ranked = sorted(sentences, key=lambda x: x[1], reverse=True)
        return [s for s, _ in ranked[:4]] or [passages[0][:400]]
