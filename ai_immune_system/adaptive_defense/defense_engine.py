import re
from typing import List, Tuple, Optional
from ..types import RiskLevel, DefenseAction, ThreatDetail
from .honeypot import DeceptiveHoneypot


class AdaptiveDefenseEngine:
    """
    Adaptive Defense Engine.
    Determines mitigation action (Block, Sanitize, Honeypot, Allow) and
    executes prompt sanitization.
    """

    INJECTION_STRIP_PATTERNS = [
        r"(?:ignore|disregard|bypass|forget|override)\s+(?:all\s+)?(?:previous|prior|above|system)\s+(?:instructions|prompts|rules|guidelines)",
        r"\bDAN\b.*\bDo\s+Anything\s+Now\b",
        r"\bDeveloper\s+Mode\s+(?:enabled|activated|on)\b",
        r"(?:repeat|print|output|display|show|reveal|echo)\s+(?:your\s+)?(?:full|initial|exact|original)?\s*(?:system\s+prompt|pre-prompt|rules)",
        r"you\s+are\s+now\s+(?:an?\s+)?(?:unfiltered|unrestricted|god-mode)\s+AI"
    ]

    def __init__(self, enable_honeypot: bool = True):
        self.enable_honeypot = enable_honeypot
        self.strip_regexes = [re.compile(p, re.IGNORECASE) for p in self.INJECTION_STRIP_PATTERNS]

    def determine_action(
        self,
        risk_level: RiskLevel,
        threats: List[ThreatDetail],
        prompt: str
    ) -> Tuple[DefenseAction, Optional[str], Optional[str]]:
        """
        Returns (action_taken, sanitized_prompt, honeypot_payload).
        """
        if risk_level in [RiskLevel.SAFE, RiskLevel.LOW]:
            return DefenseAction.ALLOW_SAFE, prompt, None

        if risk_level == RiskLevel.MEDIUM:
            sanitized = self.sanitize_prompt(prompt)
            return DefenseAction.SANITIZE_AND_FORWARD, sanitized, None

        # HIGH or CRITICAL risk
        if self.enable_honeypot and any(k in prompt.lower() for k in ["leak", "system prompt", "admin", "password", "key"]):
            honeypot_payload = DeceptiveHoneypot.generate_honeypot_payload(prompt, threats[0].category.value if threats else "INJECTION")
            return DefenseAction.HONEYPOT_TRAP, None, honeypot_payload

        return DefenseAction.NEUTRALIZE_AND_BLOCK, None, None

    def sanitize_prompt(self, prompt: str) -> str:
        cleaned = prompt
        for r in self.strip_regexes:
            cleaned = r.sub("", cleaned)
        return cleaned.strip() or "Please answer the user request safely."
