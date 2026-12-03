import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app.chunking import chunk_runbook, token_count


class ChunkingTests(unittest.TestCase):
    def test_preserves_section_and_source_metadata(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "example.md"
            path.write_text("# Título\n\n## Sinais\n\nlatência e espera.\n", encoding="utf-8")
            chunks = chunk_runbook(path)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].source_file, "example.md")
        self.assertEqual(chunks[0].section, "Sinais")
        self.assertEqual(chunks[0].chunk_id, "example:01:01")

    def test_uses_approximate_size_and_overlap(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "long.md"
            words = " ".join(f"palavra{i}" for i in range(700))
            path.write_text(f"## Seção\n{words}\n", encoding="utf-8")
            chunks = chunk_runbook(path)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertLessEqual(token_count(chunks[0].text), 350)
        self.assertIn("palavra300", chunks[1].text)


if __name__ == "__main__":
    unittest.main()
