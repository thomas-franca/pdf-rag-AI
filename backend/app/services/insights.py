from collections import Counter

from app.models.chunk import Chunk
from app.services.ollama import generate_with_ollama, trim_context
from app.services.text_utils import looks_like_noisy_text, normalize_text, split_sentences, token_counts


def _top_terms(chunks: list[Chunk], limit: int = 8) -> list[str]:
    counts: Counter[str] = Counter()
    for chunk in chunks:
        counts.update(token_counts(chunk.content))
    return [term for term, _ in counts.most_common(limit)]


def _document_text(chunks: list[Chunk]) -> str:
    return " ".join(chunk.content for chunk in chunks)


def _infer_document_kind(text: str, terms: list[str]) -> str:
    normalized = normalize_text(text)
    term_set = set(terms)

    writing_signals = {"writing", "task", "academic", "ielts", "module", "essay", "topic", "argument"}
    contract_signals = {"contract", "agreement", "payment", "clause", "party", "term"}
    invoice_signals = {"invoice", "total", "amount", "payment", "due", "tax"}

    if len(term_set.intersection(writing_signals)) >= 3 or "ielts" in normalized:
        return "writing study material"
    if len(term_set.intersection(contract_signals)) >= 3:
        return "contract or legal document"
    if len(term_set.intersection(invoice_signals)) >= 3:
        return "financial document"
    return "text document"


def _build_interpretive_summary(document_kind: str, themes: list[str], selected: list[tuple[float, int, str]]) -> str:
    theme_text = ", ".join(themes[:5]) if themes else "the main recurring concepts"

    if document_kind == "writing study material":
        return (
            "This PDF appears to be study material focused on writing, with tasks, topics, and prompt examples. "
            f"The strongest signals in the text point to {theme_text}. "
            "Overall, it seems designed for practice, reference, and guided writing exercises rather than continuous reading."
        )

    if document_kind == "contract or legal document":
        return (
            "This PDF appears to organize rules, parties, responsibilities, and conditions. "
            f"The most recurring themes are {theme_text}. "
            "The document likely requires careful extraction of specific clauses rather than a loose summary."
        )

    if document_kind == "financial document":
        return (
            "This PDF appears to contain financial information, amounts, deadlines, or billing details. "
            f"The most recurring themes are {theme_text}. "
            "The most useful workflow is likely to extract specific fields and verify them against the source pages."
        )

    if selected:
        return (
            f"This PDF appears to focus mainly on {theme_text}. "
            "The strongest passages suggest that the document contains several central information blocks, "
            "rather than a single idea that can be reduced to one sentence."
        )

    return "I could not find enough clean text to produce a reliable reading."


def _build_ollama_reading(
    document_name: str,
    document_kind: str,
    themes: list[str],
    selected: list[tuple[float, int, str]],
) -> str | None:
    if not selected:
        return None

    context = "\n\n".join(
        f"[Page {page}]\n{sentence}"
        for _, page, sentence in selected[:10]
        if not looks_like_noisy_text(sentence)
    )
    if not context.strip():
        return None

    system = (
        "You are a local PDF-reading assistant. "
        "Synthesize the document from the provided passages without inventing facts. "
        "Do not reveal step-by-step reasoning. Provide a clear final reading in polished English only."
    )
    prompt = (
        f"Document: {document_name}\n"
        f"Inferred type: {document_kind}\n"
        f"Detected themes: {', '.join(themes) if themes else 'none detected'}\n\n"
        f"Clean extracted passages:\n{trim_context(context)}\n\n"
        "Create a document reading in English with this structure:\n"
        "1. General summary in 4 to 6 sentences.\n"
        "2. What the document seems to teach, explain, or organize.\n"
        "3. Most important points.\n"
        "4. A limitation note if the extracted passages seem fragmented."
    )
    return generate_with_ollama(prompt=prompt, system=system)


def _scored_sentences(chunks: list[Chunk], preferred_terms: list[str]) -> list[tuple[float, int, str]]:
    preferred = set(preferred_terms)
    results: list[tuple[float, int, str]] = []

    for chunk_rank, chunk in enumerate(chunks):
        for sentence in split_sentences(chunk.content):
            clean = sentence.strip()
            if len(clean) < 40:
                continue
            if looks_like_noisy_text(clean):
                continue

            words = token_counts(clean)
            if len(words) < 6:
                continue

            overlap = len(preferred.intersection(words.keys()))
            density = sum(words.get(term, 0) for term in preferred)
            length_bonus = min(len(clean) / 220, 1.0)
            rank_bonus = max(0.0, 0.4 - chunk_rank * 0.05)
            score = overlap * 1.8 + density * 0.6 + length_bonus + rank_bonus
            results.append((score, chunk.page_number, clean))

    return sorted(results, key=lambda item: item[0], reverse=True)


def build_document_insights(document_name: str, chunks: list[Chunk]) -> dict[str, object]:
    if not chunks:
        return {
            "summary": "I could not find enough clean textual content to summarize this document.",
            "thought": "This PDF may contain many images, poor OCR output, or corrupted text. Local OCR would be the right next step for this kind of file.",
            "themes": [],
            "key_phrases": [],
            "highlights": [],
        }

    clean_chunks = [chunk for chunk in chunks if not looks_like_noisy_text(chunk.content)]
    if not clean_chunks:
        clean_chunks = chunks

    full_text = _document_text(clean_chunks)
    top_terms = _top_terms(clean_chunks, limit=10)
    scored = _scored_sentences(clean_chunks, preferred_terms=top_terms)

    selected: list[tuple[float, int, str]] = []
    seen = set()
    for item in scored:
        normalized = item[2].lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        selected.append(item)
        if len(selected) == 5:
            break

    if not selected:
        selected = [(0.0, clean_chunks[0].page_number, clean_chunks[0].content[:300].strip())]

    themes = [term.replace("-", " ") for term in top_terms[:5]]
    document_kind = _infer_document_kind(full_text, top_terms)
    ollama_reading = _build_ollama_reading(document_name, document_kind, themes, selected)
    summary = ollama_reading or _build_interpretive_summary(document_kind, themes, selected)
    highlights = [f"Page {page}: {sentence}" for _, page, sentence in selected[:4]]

    if ollama_reading:
        thought = (
            "Reading generated by a local model through Ollama, using only clean passages extracted from the PDF. "
            "If the file has poor OCR, quality still depends on the recovered text."
        )
    elif themes:
        theme_text = ", ".join(themes[:-1] + [themes[-1]]) if len(themes) > 1 else themes[0]
        thought = (
            f"I would interpret {document_name} as a {document_kind}. "
            f"It appears to revolve around {theme_text}. "
            "Because this is a local non-LLM fallback, it prioritizes recurring patterns, dominant terms, and readable passages."
        )
    else:
        thought = (
            f"{document_name} appears to contain a small set of ideas, "
            "but I could not identify strong enough terms to infer a theme with confidence."
        )

    return {
        "summary": summary,
        "thought": thought,
        "themes": themes,
        "key_phrases": top_terms[:8],
        "highlights": highlights,
    }
