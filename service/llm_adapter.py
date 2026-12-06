"""
LLM adapter: DeepSeek OpenAI-compatible chat completions.

The API key is read from the DEEPSEEK_API_KEY environment variable —
never hardcoded or logged.
"""
import os

import requests

DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"


class DeepSeekClient:
    # deepseek-chat is retained over the cheaper flash: flash compresses bullets
    # into fragments, violating our "keep every detail" promise. Cost diff is
    # ~$0.001 per order — correctness wins. See unit-economics.md.
    def __init__(self, api_key: str, model: str = "deepseek-chat", url: str = DEEPSEEK_URL):
        self.api_key = api_key
        self.model = model
        self.url = url

    def complete(self, prompt: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
            "stream": False,
        }
        resp = requests.post(self.url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


def build_client() -> DeepSeekClient:
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY is not set")
    return DeepSeekClient(api_key=key)
