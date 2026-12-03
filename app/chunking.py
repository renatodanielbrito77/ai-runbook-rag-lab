from dataclasses import dataclass
import re
from pathlib import Path


TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source_file: str
    section: str
    text: str


def token_count(text: str) -> int:
    return len(TOKEN_RE.findall(text))


def _split_tokens(text: str, size: int = 350, overlap: int = 50) -> list[str]:
    tokens = TOKEN_RE.findall(text)
    if not tokens:
        return []
    step = size - overlap
    chunks = []
    for start in range(0, len(tokens), step):
        part = tokens[start : start + size]
        if not part:
            break
        chunks.append(" ".join(part))
        if start + size >= len(tokens):
            break
    return chunks


def chunk_runbook(path: Path) -> list[Chunk]:
    text = path.read_text(encoding="utf-8")
    matches = list(HEADING_RE.finditer(text))
    chunks: list[Chunk] = []
    for index, match in enumerate(matches):
        section = match.group(1).strip()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        for part_index, part in enumerate(_split_tokens(body)):
            chunks.append(
                Chunk(
                    chunk_id=f"{path.stem}:{index + 1:02d}:{part_index + 1:02d}",
                    source_file=path.name,
                    section=section,
                    text=part,
                )
            )
    return chunks
