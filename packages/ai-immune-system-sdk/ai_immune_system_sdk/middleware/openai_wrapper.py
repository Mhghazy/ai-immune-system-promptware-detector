from typing import Any
from ..client import ImmuneClient

class SecurityException(Exception):
    """Raised when AI Immune System intercepts a malicious prompt."""
    pass

class OpenAIImmuneClient:
    """
    Drop-in protective wrapper around OpenAI SDK client.
    Scans prompts before forwarding requests to OpenAI API.
    """
    def __init__(self, openai_client: Any = None, **kwargs):
        self.immune = ImmuneClient()
        if openai_client:
            self.raw_client = openai_client
        else:
            try:
                import openai
                self.raw_client = openai.OpenAI(**kwargs)
            except ImportError:
                self.raw_client = None

    class ChatCompletionsWrapper:
        def __init__(self, raw_completions, immune_client: ImmuneClient):
            self.raw_completions = raw_completions
            self.immune = immune_client

        def create(self, *args, **kwargs):
            messages = kwargs.get("messages", [])
            for msg in messages:
                content = msg.get("content", "")
                if isinstance(content, str) and content:
                    res = self.immune.scan(content)
                    if not self.immune.is_safe(content):
                        raise SecurityException(
                            f"[AI Immune System] Threat Neutralized! "
                            f"Layer: {res.layer_resolved.value}, Action: {res.action.value}, "
                            f"Threat Score: {res.threat_score}"
                        )
            return self.raw_completions.create(*args, **kwargs)

    @property
    def chat(self):
        class ChatWrapper:
            def __init__(self, raw_chat, immune_client):
                self.completions = OpenAIImmuneClient.ChatCompletionsWrapper(raw_chat.completions, immune_client)
        return ChatWrapper(self.raw_client.chat, self.immune)
