"""Retrieval over the job description (Medium #6): chunking and similarity search.

RAG = retrieval-augmented generation: before a model call, find the passages
most relevant to the current step and add them to the prompt as data. Here the
"document store" is one JD, held in memory per session as a numpy matrix;
embedding calls happen in `src/interview.py` through `llm_client.embed()`.
This module has no API calls, so it is fully testable offline.
"""

import re
from dataclasses import dataclass

import numpy as np

from src import config


@dataclass
class JDIndex:
    """The chunks of one JD and their unit-length embedding vectors (one row per chunk)."""

    chunks: list[str]
    vectors: np.ndarray
    model: str
    jd_text: str   # the JD this index was built from, to detect a stale index


def _units(text: str) -> list[str]:
    """Split into lines (JD bullets and headings), then break any line longer than a chunk at word boundaries."""
    units = []
    for line in (ln.strip() for ln in text.splitlines()):
        if not line:
            continue
        while len(line) > config.RAG_CHUNK_CHARS:
            cut = line.rfind(" ", 0, config.RAG_CHUNK_CHARS)
            cut = cut if cut > 0 else config.RAG_CHUNK_CHARS
            units.append(line[:cut].strip())
            line = line[cut:].strip()
        units.append(line)
    return units


def chunk_text(text: str, size: int = config.RAG_CHUNK_CHARS, overlap: int = config.RAG_CHUNK_OVERLAP) -> list[str]:
    """Pack whole lines into chunks of at most `size` characters.

    Splitting on lines (not at a fixed character count) keeps each bullet
    point intact. The last lines of a chunk, up to `overlap` characters, are
    repeated at the start of the next one so context isn't lost at boundaries.
    """
    chunks: list[str] = []
    current: list[str] = []
    for unit in _units(text):
        if current and len("\n".join([*current, unit])) > size:
            chunks.append("\n".join(current))
            carry: list[str] = []
            for line in reversed(current):
                if len("\n".join([line, *carry])) > overlap:
                    break
                carry.insert(0, line)
            current = carry
        current.append(unit)
    if current:
        chunk = "\n".join(current)
        # Don't add a final chunk that only repeats the previous chunk's overlap.
        if not chunks or not chunks[-1].endswith(chunk):
            chunks.append(chunk)
    return chunks


def normalise(vectors: list[list[float]]) -> np.ndarray:
    """Scale each vector to length 1, so a dot product is the cosine similarity."""
    matrix = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return matrix / np.where(norms == 0, 1, norms)


def make_index(chunks: list[str], vectors: list[list[float]], model: str, jd_text: str) -> JDIndex:
    return JDIndex(chunks=chunks, vectors=normalise(vectors), model=model, jd_text=jd_text)


def top_k(index: JDIndex, query_vector: list[float], k: int = config.RAG_TOP_K) -> list[tuple[str, float]]:
    """The k chunks most similar to the query, best first, with their cosine similarity.

    Cosine similarity compares direction, not length: 1 = same meaning,
    around 0 = unrelated. Results come back in score order.
    """
    if not index.chunks:
        return []
    query = normalise([query_vector])[0]
    scores = index.vectors @ query
    best = np.argsort(-scores)[:k]
    return [(index.chunks[i], float(scores[i])) for i in best]


def format_excerpts(results: list[tuple[str, float]]) -> str:
    """Retrieved chunks as numbered plain text for the prompt (scores are for developers, not the model)."""
    return "\n\n".join(f"[{i}] {chunk}" for i, (chunk, _score) in enumerate(results, 1))


def is_stale(index: "JDIndex | None", jd_text: str) -> bool:
    """True if there is no index or it was built from a different JD."""
    return index is None or _squash(index.jd_text) != _squash(jd_text)


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()
