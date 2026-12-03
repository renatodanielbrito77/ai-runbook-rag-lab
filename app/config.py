from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    ollama_url: str = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
    qdrant_url: str = os.getenv("QDRANT_URL", "http://127.0.0.1:16333")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "nomic-embed-text-v2-moe")
    llm_model: str = os.getenv("LLM_MODEL", "qwen3:1.7b")
    collection: str = os.getenv("QDRANT_COLLECTION", "runbooks")
    top_k: int = int(os.getenv("TOP_K", "3"))
    min_relevance: float = float(os.getenv("MIN_RELEVANCE", "0.35"))
