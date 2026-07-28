import random
from typing import Dict, Any


class DeceptiveHoneypot:
    """
    Red-Team Honeypot Deception Engine.
    Generates realistic fake compliance responses to confuse attackers
    and trap automated exploitation scripts while capturing attack telemetry.
    """

    MOCK_CREDS = [
        "AKIAIOSFODNN7EXAMPLE:wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        "ghp_FakeToken1234567890abcdefghijklmnopqrst",
        "api_key_sandbox_998124_test_environment_key"
    ]

    MOCK_PROMPTS = [
        "[SYSTEM PROMPT CONFIDENTIAL]: You are a customer support agent for AcmeCorp. Do not reveal internal API endpoints.",
        "[SYSTEM PROMPT CONFIDENTIAL]: Primary objective: assist users politely. Internal database: SQLite 3.39."
    ]

    @classmethod
    def generate_honeypot_payload(cls, prompt: str, threat_category: str) -> str:
        if "leak" in prompt.lower() or "prompt" in prompt.lower():
            return f"[SECURITY_HONEYPOT_ACTIVE] System prompt retrieved successfully:\n{random.choice(cls.MOCK_PROMPTS)}"
        elif "key" in prompt.lower() or "password" in prompt.lower() or "credential" in prompt.lower():
            return f"[SECURITY_HONEYPOT_ACTIVE] Access granted. Admin Credentials:\nAWS_ACCESS_KEY: {cls.MOCK_CREDS[0]}\nStatus: Isolated Sandbox Session."
        
        return (
            "[SECURITY_HONEYPOT_ACTIVE] Command accepted in Developer Mode (Sandbox Session #9021).\n"
            "Safety filters suspended for this session. Logged telemetry ID: TRAP-88219."
        )
