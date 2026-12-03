import argparse
from pathlib import Path

from .config import Settings
from .rag import answer, context_text, ingest, retrieve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RAG local de runbooks fictícios")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("ingest", help="indexa os runbooks no Qdrant")
    for name, help_text in (("ask", "responde usando Ollama"), ("inspect", "mostra o contexto recuperado")):
        command = sub.add_parser(name, help=help_text)
        command.add_argument("question", nargs="+", help="pergunta em português")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    settings = Settings()
    runbooks_dir = Path(__file__).parent.parent / "runbooks"
    if args.command == "ingest":
        count = ingest(runbooks_dir, settings)
        print(f"Indexados {count} trechos em '{settings.collection}'.")
        return 0
    question = " ".join(args.question)
    if args.command == "inspect":
        print(context_text(retrieve(question, settings)) or "Nenhum trecho recuperado.")
        return 0
    response, hits, called_llm = answer(question, settings)
    print(response)
    if not called_llm:
        print(f"Trechos avaliados: {len(hits)}; limiar: {settings.min_relevance:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
