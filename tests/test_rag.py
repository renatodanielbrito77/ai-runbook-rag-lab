import unittest
from unittest.mock import patch

from app.config import Settings
from app.ollama import Ollama
from app.rag import answer


class RagTests(unittest.TestCase):
    def test_ollama_uses_model_prefixes(self):
        settings = Settings()
        with patch(
            "app.ollama.request_json",
            side_effect=[{"embeddings": [[0.1, 0.2]]}, {"embeddings": [[0.3, 0.4]]}],
        ) as request:
            client = Ollama(settings)
            client.embed_query("pergunta")
            client.embed_document("trecho")
        self.assertEqual(request.call_args_list[0].args[2]["input"], "search_query: pergunta")
        self.assertEqual(request.call_args_list[1].args[2]["input"], "search_document: trecho")

    def test_ollama_generation_is_bounded_and_deterministic(self):
        settings = Settings()
        with patch("app.ollama.request_json", return_value={"response": "ok"}) as request:
            answer = Ollama(settings).generate("contexto")
        self.assertEqual(answer, "ok")
        payload = request.call_args.args[2]
        self.assertFalse(payload["think"])
        self.assertEqual(payload["options"], {"temperature": 0, "num_predict": 256})

    def test_abstains_without_calling_llm(self):
        settings = Settings(min_relevance=0.8)
        hits = [{"score": 0.2, "payload": {"source_file": "x.md", "section": "S", "text": "x"}}]
        with patch("app.rag.retrieve", return_value=hits), patch("app.rag.Ollama.generate") as generate:
            response, _, called = answer("pergunta sem evidência", settings)
        self.assertFalse(called)
        self.assertIn("Abstenção", response)
        generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
