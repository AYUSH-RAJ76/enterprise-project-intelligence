import hashlib, math
from abc import ABC, abstractmethod

class EmbeddingService(ABC):
    model_name: str
    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]: raise NotImplementedError
    def embed(self, text: str) -> list[float]: return self.embed_batch([text])[0]

class SentenceTransformerEmbedding(EmbeddingService):
    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        self.model_name = model_name; self._model = None
    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return self._model
    def embed_batch(self, texts): return self._load().encode(texts, normalize_embeddings=True).tolist()

class BGEEmbedding(SentenceTransformerEmbedding):
    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"): super().__init__(model_name)

class CachedEmbeddingService(EmbeddingService):
    def __init__(self, backend: EmbeddingService): self.backend, self.model_name, self.cache = backend, backend.model_name, {}
    def embed_batch(self, texts):
        missing = [x for x in texts if x not in self.cache]
        for text, vector in zip(missing, self.backend.embed_batch(missing)): self.cache[text] = vector
        return [self.cache[x] for x in texts]

