from app.services.chunking import chunk_text


def test_chunk_text_respects_overlap() -> None:
    text = "A" * 20 + "B" * 20 + "C" * 20
    chunks = chunk_text(text, chunk_size=25, chunk_overlap=5)

    assert len(chunks) == 3
    assert chunks[0][-5:] == chunks[1][:5]


def test_chunk_text_returns_empty_for_blank_content() -> None:
    assert chunk_text("   \n\t  ") == []
