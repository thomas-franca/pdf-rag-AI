import re
import unicodedata
from collections import Counter


NOISE_MARKERS = set("\\_|â€ â€¡Â©Â¬Â±Ã·Ã—Ã¾Ã¿Å“Å’Å‚ÅÄ‘ÄÃ°ÃÂµÂ§Â¤Â¦Â¨Â«Â»")

STOPWORDS = {
    "a",
    "ao",
    "aos",
    "as",
    "com",
    "como",
    "da",
    "das",
    "de",
    "do",
    "dos",
    "e",
    "ela",
    "ele",
    "em",
    "entre",
    "era",
    "essa",
    "esse",
    "esta",
    "este",
    "foi",
    "ha",
    "isso",
    "isto",
    "ja",
    "la",
    "mais",
    "mas",
    "na",
    "nas",
    "no",
    "nos",
    "o",
    "os",
    "ou",
    "para",
    "pela",
    "pelas",
    "pelo",
    "pelos",
    "por",
    "qual",
    "que",
    "quem",
    "se",
    "sem",
    "ser",
    "seu",
    "sua",
    "suas",
    "seus",
    "tambem",
    "tem",
    "um",
    "uma",
    "unas",
    "uns",
    "the",
    "and",
    "for",
    "from",
    "into",
    "that",
    "this",
    "their",
    "there",
    "with",
}


def normalize_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(char for char in normalized if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", without_accents).strip()


def _token_has_noise(token: str) -> bool:
    if any(char in NOISE_MARKERS for char in token):
        return True
    if token.count("+") + token.count("=") + token.count("*") > 1:
        return True
    if re.search(r"[A-Za-z][^A-Za-z0-9\s]{1,}[A-Za-z]", token):
        return True
    return False


def _wordish_ratio(text: str) -> float:
    tokens = re.findall(r"\S+", text)
    if not tokens:
        return 0.0
    wordish = sum(1 for token in tokens if re.search(r"[A-Za-z]{3,}", token) and not _token_has_noise(token))
    return wordish / len(tokens)


def looks_like_noisy_text(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return True

    total = len(stripped)
    weird_chars = sum(
        1
        for char in stripped
        if (ord(char) > 127 and not unicodedata.category(char).startswith(("L", "N")))
        or unicodedata.category(char) in {"Co", "Cs", "Cn"}
    )
    symbol_chars = sum(
        1
        for char in stripped
        if unicodedata.category(char).startswith("S") and char not in {"%", "$", "&"}
    )
    replacement_chars = stripped.count("\ufffd")
    tokens = re.findall(r"\S+", stripped)
    noisy_tokens = sum(1 for token in tokens if _token_has_noise(token))
    wordish_ratio = _wordish_ratio(stripped)

    if replacement_chars > 0:
        return True
    if noisy_tokens >= 2:
        return True
    if tokens and noisy_tokens / len(tokens) > 0.08:
        return True
    if weird_chars / total > 0.08:
        return True
    if symbol_chars / total > 0.15:
        return True
    if len(stripped) > 80 and wordish_ratio < 0.45:
        return True
    return False


def clean_extracted_text(text: str) -> str:
    cleaned_lines: list[str] = []
    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if len(line) < 2:
            continue
        line = line.replace("ï¬", "fi").replace("ï¬‚", "fl")
        line = line.replace("Ã¯Â¬Â", "fi").replace("Ã¯Â¬â€š", "fl")
        if looks_like_noisy_text(line):
            continue
        cleaned_lines.append(line)

    collapsed = "\n".join(cleaned_lines).strip()
    collapsed = re.sub(r"[^\S\r\n]+", " ", collapsed)
    return collapsed.strip()


def tokenize(text: str) -> list[str]:
    normalized = normalize_text(text)
    tokens = re.findall(r"\b[\w-]+\b", normalized)
    return [token for token in tokens if len(token) > 2 and token not in STOPWORDS]


def token_counts(text: str) -> Counter[str]:
    return Counter(tokenize(text))


def split_sentences(text: str) -> list[str]:
    collapsed = re.sub(r"\s+", " ", text).strip()
    if not collapsed:
        return []
    parts = re.split(r"(?<=[.!?])\s+", collapsed)
    return [part.strip() for part in parts if part.strip()]


def readable_text_ratio(text: str) -> float:
    collapsed = clean_extracted_text(text)
    if not text.strip():
        return 0.0
    return len(collapsed) / max(len(text.strip()), 1)
