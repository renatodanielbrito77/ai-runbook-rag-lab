from pathlib import Path

from .chunking import Chunk, chunk_runbook
from .config import Settings
from .ollama import Ollama
from .qdrant import Qdrant


def ingest(runbooks_dir: Path, settings: Settings) -> int:
    chunks: list[Chunk] = []
    for path in sorted(runbooks_dir.glob("*.md")):
        chunks.extend(chunk_runbook(path))
    if not chunks:
        raise RuntimeError(f"Nenhum runbook encontrado em {runbooks_dir}")
    ollama = Ollama(settings)
    vectors = [ollama.embed_document(chunk.text) for chunk in chunks]
    Qdrant(settings).upsert(chunks, vectors)
    return len(chunks)


def retrieve(question: str, settings: Settings) -> list[dict]:
    vector = Ollama(settings).embed_query(question)
    return Qdrant(settings).search(vector, max(1, min(settings.top_k, 3)))


def context_text(hits: list[dict]) -> str:
    return "\n\n".join(
        f"[{hit['payload']['chunk_id']}] arquivo={hit['payload']['source_file']} | "
        f"seção={hit['payload']['section']} | score={hit.get('score', 0):.4f}\n"
        f"{hit['payload']['text']}"
        for hit in hits
    )


def answer(question: str, settings: Settings) -> tuple[str, list[dict], bool]:
    hits = retrieve(question, settings)
    relevant = [hit for hit in hits if hit.get("score", 0) >= settings.min_relevance]
    if not relevant:
        return (
            "Abstenção: não há trecho dos runbooks com relevância mínima suficiente para responder.",
            hits,
            False,
        )
    prompt = f"""Você responde em português sobre runbooks fictícios.
Use somente os trechos no CONTEXTO. Não invente fatos, não use conhecimento externo e não transforme similaridade em prova de causa ou aplicabilidade ao estado real.
Se o contexto não sustentar a pergunta, responda exatamente que não há evidência suficiente.
Não inclua diagnóstico, severidade, recomendação de remediação, agente ou execução de ferramentas.
Responda de modo conciso e cite no texto as fontes no formato [arquivo, seção].

PERGUNTA:
{question}

CONTEXTO:
{context_text(relevant)}
"""
    generated = Ollama(settings).generate(prompt)
    citations = "; ".join(
        f"{hit['payload']['source_file']} — {hit['payload']['section']}" for hit in relevant
    )
    return f"{generated}\n\nFontes recuperadas: {citations}", hits, True
