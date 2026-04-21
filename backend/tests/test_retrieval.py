from app.services.embeddings import build_fake_embedding, serialize_embedding
from app.services.retrieval import rank_chunks


class DummyChunk:
    def __init__(self, chunk_id: int, content: str) -> None:
        self.id = chunk_id
        self.content = content
        self.page_number = 1
        self.embedding = serialize_embedding(build_fake_embedding(content))


def test_rank_chunks_returns_most_similar_items_first() -> None:
    chunks = [
        DummyChunk(1, "invoice total amount due and payment date"),
        DummyChunk(2, "machine learning embeddings and retrieval"),
        DummyChunk(3, "gardening notes and vegetables"),
    ]

    ranked = rank_chunks("How does retrieval work with embeddings?", chunks, limit=2)

    assert len(ranked) == 2
    assert ranked[0].id == 2
