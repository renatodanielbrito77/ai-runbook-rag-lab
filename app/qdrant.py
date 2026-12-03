from dataclasses import asdict
import hashlib

from .chunking import Chunk
from .config import Settings
from .http import ServiceError, request_json


class Qdrant:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.base = f"{settings.qdrant_url}/collections/{settings.collection}"

    def ensure_collection(self, dimension: int) -> None:
        try:
            result = request_json("GET", self.base)
            vectors = result.get("result", {}).get("config", {}).get("params", {}).get("vectors", {})
            existing_size = vectors.get("size") if isinstance(vectors, dict) else None
            if existing_size is not None and existing_size != dimension:
                raise RuntimeError(
                    f"A coleção '{self.settings.collection}' usa dimensão {existing_size}; "
                    f"o modelo atual retornou {dimension}."
                )
        except ServiceError as exc:
            if exc.status_code != 404:
                raise
            request_json(
                "PUT",
                self.base,
                {"vectors": {"size": dimension, "distance": "Cosine"}},
            )

    def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        if not chunks:
            return
        if len(chunks) != len(vectors):
            raise ValueError("A quantidade de chunks e vetores precisa ser igual.")
        self.ensure_collection(len(vectors[0]))
        points = []
        for chunk, vector in zip(chunks, vectors):
            point_id = int(hashlib.sha256(chunk.chunk_id.encode()).hexdigest()[:15], 16)
            points.append({"id": point_id, "vector": vector, "payload": asdict(chunk)})
        request_json("PUT", f"{self.base}/points?wait=true", {"points": points})

    def search(self, vector: list[float], limit: int) -> list[dict]:
        try:
            result = request_json(
                "POST",
                f"{self.base}/points/query",
                {"query": vector, "limit": limit, "with_payload": True},
            )
            return result.get("result", {}).get("points", [])
        except ServiceError as exc:
            if exc.status_code != 404:
                raise
            result = request_json(
                "POST",
                f"{self.base}/points/search",
                {"vector": vector, "limit": limit, "with_payload": True},
            )
            return result.get("result", [])
