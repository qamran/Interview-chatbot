import numpy as np
import pytest

from src import config
from src.rag import chunk_text, format_excerpts, is_stale, make_index, normalise, top_k

JD = "\n".join(
    [
        "Backend Engineer (Python)",
        "About us: we run an e-commerce order platform with 2 million orders per month.",
        "Responsibilities:",
        *[f"- Responsibility number {i} with some detail about APIs, queues and databases" for i in range(8)],
        "Requirements:",
        *[f"- Requirement number {i}: experience with Python, PostgreSQL and AWS" for i in range(8)],
    ]
)


def test_chunks_respect_size_and_keep_lines_whole():
    chunks = chunk_text(JD, size=300, overlap=80)
    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)
    lines = set(JD.splitlines())
    assert all(line in lines for c in chunks for line in c.splitlines())


def test_chunks_cover_every_line():
    chunks = chunk_text(JD, size=300, overlap=80)
    covered = {line for c in chunks for line in c.splitlines()}
    assert covered == set(JD.splitlines())


def test_overlap_repeats_the_end_of_the_previous_chunk():
    chunks = chunk_text(JD, size=300, overlap=80)
    for previous, current in zip(chunks, chunks[1:]):
        assert current.splitlines()[0] in previous.splitlines()


def test_no_overlap_when_disabled():
    chunks = chunk_text(JD, size=300, overlap=0)
    assert sum(len(c.splitlines()) for c in chunks) == len(JD.splitlines())


def test_long_line_is_split_at_word_boundaries():
    words = " ".join(f"word{i}" for i in range(400))
    chunks = chunk_text(words)
    assert all(len(c) <= config.RAG_CHUNK_CHARS for c in chunks)
    assert " ".join(chunks).split() == words.split()


def test_short_text_is_one_chunk_and_blank_text_none():
    assert chunk_text("Python developer\n\nRemote") == ["Python developer\nRemote"]
    assert chunk_text("  \n\n ") == []


def test_normalise_gives_unit_vectors_and_handles_zero():
    matrix = normalise([[3.0, 4.0], [0.0, 0.0]])
    assert np.allclose(matrix[0], [0.6, 0.8])
    assert np.allclose(matrix[1], [0.0, 0.0])


def test_top_k_ranks_by_cosine_similarity():
    index = make_index(["python", "sql", "aws"], [[1, 0, 0], [0, 1, 0], [0.7, 0.7, 0]], "m", "jd")
    results = top_k(index, [2, 0.1, 0], k=2)  # length doesn't matter, direction does
    assert [chunk for chunk, _ in results] == ["python", "aws"]
    assert results[0][1] == pytest.approx(0.9988, abs=1e-3)


def test_top_k_with_fewer_chunks_than_k_and_empty_index():
    index = make_index(["only"], [[1, 0]], "m", "jd")
    assert [c for c, _ in top_k(index, [1, 0], k=5)] == ["only"]
    empty = make_index([], np.zeros((0, 2)), "m", "jd")
    assert top_k(empty, [1, 0]) == []


def test_format_excerpts_numbers_chunks_without_scores():
    text = format_excerpts([("first chunk", 0.91), ("second chunk", 0.5)])
    assert text == "[1] first chunk\n\n[2] second chunk"


def test_is_stale_ignores_whitespace_only_changes():
    index = make_index(["a"], [[1.0]], "m", "Python  developer\nRemote")
    assert not is_stale(index, "Python developer Remote ")
    assert is_stale(index, "Java developer")
    assert is_stale(None, "anything")
