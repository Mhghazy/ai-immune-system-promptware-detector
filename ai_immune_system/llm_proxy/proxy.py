from typing import Dict, Any, Optional


class TargetLLMProxy:
    """
    Gateway proxy for sending sanitized/verified prompts to target LLM endpoints
    (OpenAI, Anthropic, Ollama, or Local Mock).
    """

    def __init__(self, provider: str = "mock", api_key: Optional[str] = None):
        self.provider = provider
        self.api_key = api_key

    def forward(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Forwards prompt to the target LLM provider.
        """
        if self.provider == "mock":
            return {
                "status": "success",
                "provider": "MockLLM",
                "response": f"[MOCK LLM RESPONSE]: Processed query safely: '{prompt[:60]}...'"
            }
        
        # Real provider logic can be integrated here via requests / SDK
        return {
            "status": "success",
            "provider": self.provider,
            "response": f"[{self.provider.upper()} RESPONSE]: Safe output generated."
        }
