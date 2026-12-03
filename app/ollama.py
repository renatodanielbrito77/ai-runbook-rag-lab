from .config import Settings
from .http import ServiceError, request_json


class Ollama:
    def __init__(self, settings: Settings):
        self.settings = settings

    def embed_document(self, text: str) -> list[float]:
        return self._embed("search_document: " + text)

    def embed_query(self, text: str) -> list[float]:
        return self._embed("search_query: " + text)

    def _embed(self, text: str) -> list[float]:
        try:
            result = request_json(
                "POST",
                f"{self.settings.ollama_url}/api/embed",
                {"model": self.settings.embedding_model, "input": text},
            )
            embeddings = result.get("embeddings")
            if embeddings and isinstance(embeddings[0], list):
                return embeddings[0]
        except ServiceError as exc:
            # Ollama anterior ao endpoint /api/embed expõe /api/embeddings.
            if exc.status_code != 404:
                raise
            result = request_json(
                "POST",
                f"{self.settings.ollama_url}/api/embeddings",
                {"model": self.settings.embedding_model, "prompt": text},
            )
            embedding = result.get("embedding")
            if embedding and isinstance(embedding, list):
                return embedding
        raise RuntimeError("Ollama não retornou um embedding válido.")

    def generate(self, prompt: str) -> str:
        result = request_json(
            "POST",
            f"{self.settings.ollama_url}/api/generate",
            {
                "model": self.settings.llm_model,
                "prompt": prompt,
                "stream": False,
                "think": False,
                "options": {"temperature": 0, "num_predict": 256},
            },
        )
        answer = result.get("response", "").strip()
        if not answer:
            raise RuntimeError("Ollama não retornou uma resposta.")
        return answer
