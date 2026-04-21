import json


def build_fake_embedding(text: str, dimensions: int = 12) -> list[float]:
    vector = [0.0] * dimensions
    if not text.strip():
        return vector

    for index, char in enumerate(text.lower()):
        slot = index % dimensions
        vector[slot] += (ord(char) % 31) / 31
    return vector


def embed_text(text: str) -> list[float]:
    if not text.strip():
        return []
    return build_fake_embedding(text)


def embed_texts(texts: list[str]) -> list[list[float]]:
    return [build_fake_embedding(text) if text.strip() else [] for text in texts]


def serialize_embedding(values: list[float]) -> str:
    return json.dumps(values)


def deserialize_embedding(value: str) -> list[float]:
    if not value:
        return []
    return json.loads(value)
