from collections import Counter
from math import log, sqrt

from app.models.chunk import Chunk
from app.services.embeddings import deserialize_embedding, embed_text
from app.services.text_utils import normalize_text, token_counts, tokenize


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    numerator = sum(x * y for x, y in zip(a, b, strict=False))
    denominator_left = sqrt(sum(x * x for x in a))
    denominator_right = sqrt(sum(y * y for y in b))
    if denominator_left == 0 or denominator_right == 0:
        return 0.0
    return numerator / (denominator_left * denominator_right)


def lexical_score(question: str, chunk_text: str, corpus_document_frequency: Counter[str], total_chunks: int) -> float:
    query_tokens = tokenize(question)
    if not query_tokens:
        return 0.0

    counts = token_counts(chunk_text)
    score = 0.0

    for token in query_tokens:
        term_frequency = counts.get(token, 0)
        if term_frequency == 0:
            continue
        inverse_document_frequency = log((1 + total_chunks) / (1 + corpus_document_frequency[token])) + 1
        score += term_frequency * inverse_document_frequency

    normalized_query = normalize_text(question)
    normalized_chunk = normalize_text(chunk_text)
    if normalized_query and normalized_query in normalized_chunk:
        score += 3.0

    overlap = len(set(query_tokens).intersection(counts.keys()))
    score += overlap * 0.8
    return score


def rank_chunks(question: str, chunks: list[Chunk], limit: int) -> list[Chunk]:
    question_embedding = embed_text(question)
    chunk_token_sets = [set(tokenize(chunk.content)) for chunk in chunks]
    document_frequency: Counter[str] = Counter()
    for token_set in chunk_token_sets:
        document_frequency.update(token_set)

    scored = sorted(
        chunks,
        key=lambda chunk: (
            lexical_score(question, chunk.content, document_frequency, max(len(chunks), 1)) * 0.7
            + cosine_similarity(question_embedding, deserialize_embedding(chunk.embedding)) * 0.3
        ),
        reverse=True,
    )
    return scored[:limit]
