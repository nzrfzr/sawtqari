"""ML layer terisolasi (architecture.md §2.5).

Satu-satunya modul yang tahu detail model speaker recognition. Kalau model
diganti, cukup tambah implementasi `EmbeddingModel` baru di sini (PRD §9).
"""

from app.services.ml.embedding_model import (
    MODEL_VERSION,
    EmbeddingModel,
    SpeechBrainEcapaModel,
    get_embedding_model,
)

__all__ = ["MODEL_VERSION", "EmbeddingModel", "SpeechBrainEcapaModel", "get_embedding_model"]
