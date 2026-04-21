from difflib import SequenceMatcher

from app.models.chunk import Chunk
from app.services.ollama import generate_with_ollama, trim_context
from app.services.text_utils import looks_like_noisy_text, normalize_text, split_sentences, tokenize


def _score_sentence(question_tokens: set[str], normalized_question: str, sentence: str, chunk_rank: int) -> float:
    sentence_tokens = set(tokenize(sentence))
    overlap = len(question_tokens.intersection(sentence_tokens))
    coverage = overlap / max(len(question_tokens), 1)
    semantic_hint = SequenceMatcher(None, normalized_question, normalize_text(sentence)).ratio()
    starts_with_signal = 0.2 if sentence[:1].isupper() else 0.0
    rank_bonus = max(0.0, 0.4 - (chunk_rank * 0.08))
    return overlap + coverage + semantic_hint + starts_with_signal + rank_bonus


def _build_local_answer(question: str, chunks: list[Chunk]) -> str:
    if not chunks:
        return "I could not find enough context in the document to answer that question."

    question_tokens = set(tokenize(question))
    normalized_question = normalize_text(question)
    candidates: list[tuple[float, int, str]] = []

    for chunk_rank, chunk in enumerate(chunks):
        for sentence in split_sentences(chunk.content):
            cleaned = sentence.strip()
            if not cleaned:
                continue
            if looks_like_noisy_text(cleaned):
                continue
            score = _score_sentence(question_tokens, normalized_question, cleaned, chunk_rank)
            if score > 0.45:
                candidates.append((score, chunk.page_number, cleaned.rstrip(".")))

    if not candidates:
        first_chunk = chunks[0]
        snippet = first_chunk.content[:350].strip()
        return (
            "I could not find a sentence that directly answers the question, "
            f"but this seems to be the most relevant passage: page {first_chunk.page_number}: {snippet}"
        )

    candidates.sort(key=lambda item: item[0], reverse=True)
    top_sentences: list[tuple[float, int, str]] = []
    seen_sentences: set[str] = set()
    for candidate in candidates:
        normalized_sentence = normalize_text(candidate[2])
        if normalized_sentence in seen_sentences:
            continue
        seen_sentences.add(normalized_sentence)
        top_sentences.append(candidate)
        if len(top_sentences) == 3:
            break

    summary = " ".join(sentence for _, _, sentence in top_sentences)
    pages = ", ".join(str(page) for page in sorted({page for _, page, _ in top_sentences}))
    return f"{summary}. Sources consulted: pages {pages}."


def build_answer(question: str, chunks: list[Chunk], document_name: str) -> str:
    ollama_answer = _build_ollama_answer(question, chunks, document_name)
    if ollama_answer:
        return ollama_answer
    return _build_local_answer(question, chunks)


def _build_ollama_answer(question: str, chunks: list[Chunk], document_name: str) -> str | None:
    if not chunks:
        return None

    context = "\n\n".join(
        f"[Page {chunk.page_number}]\n{chunk.content}"
        for chunk in chunks
        if not looks_like_noisy_text(chunk.content)
    )
    if not context.strip():
        return None

    system = (
        "You are a local document-reading assistant. "
        "Answer in polished English only. Use only the provided context. "
        "If the context does not contain the answer, say so clearly. "
        "Do not invent facts. Cite page numbers when you use information from the context."
    )
    prompt = (
        f"Document: {document_name}\n\n"
        f"Question: {question}\n\n"
        f"Retrieved context:\n{trim_context(context)}\n\n"
        "Write a direct, useful, concise answer in English. End with a line formatted as: Sources: pages ..."
    )
    return generate_with_ollama(prompt=prompt, system=system)
