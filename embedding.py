# embedding.py
import math
from config import EMBEDDING_MODEL

try:
    from foundry_local_sdk import FoundryLocalManager
    _foundry_available = True
except ImportError:
    _foundry_available = False

_embed_model = None


def _get_embed_model():
    global _embed_model
    if _embed_model is not None:
        return _embed_model
    from foundry_manager import get_manager
    manager = get_manager()
    if manager is None:
        return None
    _embed_model = manager.catalog.get_model(EMBEDDING_MODEL)
    _embed_model.download()
    _embed_model.load()
    return _embed_model


def _foundry_embed(text: str) -> list[float]:
    model = _get_embed_model()
    if model is None:
        raise Exception("Model yüklenemedi")
    client = model.get_embedding_client()
    response = client.embeddings.create(input=[text], model=model.id)
    return response.data[0].embedding


_global_vocab: list[str] = []


def _placeholder_embed(text: str) -> list[float]:
    global _global_vocab
    words = text.lower().split()
    word_count = {}
    for w in words:
        word_count[w] = word_count.get(w, 0) + 1
        if w not in _global_vocab:
            _global_vocab.append(w)
    n = len(words) or 1
    return [word_count.get(w, 0) / n for w in _global_vocab]


def reset_vocab() -> None:
    global _global_vocab
    _global_vocab = []


def embed_text(text: str) -> list[float]:
    text = text.strip()
    if not text:
        return []
    if _foundry_available:
        try:
            return _foundry_embed(text)
        except Exception as e:
            print(f"[Embedding] hata, fallback: {e}")
    return _placeholder_embed(text)


def embed_batch(texts: list[str], show_progress: bool = True) -> list[list[float]]:
    vectors = []
    for i, text in enumerate(texts):
        vectors.append(embed_text(text))
        if show_progress and (i + 1) % 10 == 0:
            print(f"[Embedding] {i + 1}/{len(texts)} tamamlandı…")
    return vectors


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    len_a, len_b = len(vec_a), len(vec_b)
    if len_a == 0 or len_b == 0:
        return 0.0
    if len_a < len_b:
        vec_a = vec_a + [0.0] * (len_b - len_a)
    elif len_b < len_a:
        vec_b = vec_b + [0.0] * (len_a - len_b)
    dot   = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a * a for a in vec_a))
    mag_b = math.sqrt(sum(b * b for b in vec_b))
    if mag_a == 0.0 or mag_b == 0.0:
        return 0.0
    return dot / (mag_a * mag_b)
