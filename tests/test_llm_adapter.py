"""LLM adapter tests at the HTTP seam — no real API calls."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from llm_adapter import DeepSeekClient, build_client  # noqa: E402


class TestDeepSeekClient(unittest.TestCase):
    def test_complete_returns_message_content(self):
        client = DeepSeekClient(api_key="test-key", model="deepseek-chat")
        mock_resp = MagicMock()
        mock_resp.raise_for_status = MagicMock()
        mock_resp.json.return_value = {
            "choices": [{"message": {"content": "TAILORED RESUME"}}]
        }
        with patch("llm_adapter.requests.post", return_value=mock_resp) as post:
            result = client.complete("a prompt")
        self.assertEqual(result, "TAILORED RESUME")
        kwargs = post.call_args.kwargs
        self.assertEqual(kwargs["json"]["model"], "deepseek-chat")
        self.assertEqual(kwargs["json"]["messages"][0]["content"], "a prompt")
        self.assertTrue(kwargs["headers"]["Authorization"].startswith("Bearer "))

    def test_default_model_preserves_detail(self):
        client = DeepSeekClient(api_key="k")
        # deepseek-chat keeps full sentences; flash compresses into fragments and
        # breaks our "keep every detail" promise. Cost difference is negligible.
        self.assertEqual(client.model, "deepseek-chat")

    def test_build_client_reads_env_and_raises_if_missing(self):
        with patch.dict("os.environ", {"DEEPSEEK_API_KEY": "sk-from-env"}, clear=False):
            client = build_client()
        self.assertIsInstance(client, DeepSeekClient)
        self.assertEqual(client.api_key, "sk-from-env")

    def test_build_client_raises_without_key(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(RuntimeError):
                build_client()


if __name__ == "__main__":
    unittest.main(verbosity=2)
