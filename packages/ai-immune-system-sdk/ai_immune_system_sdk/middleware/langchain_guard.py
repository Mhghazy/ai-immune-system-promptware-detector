from ..client import ImmuneClient

class SecurityViolationError(Exception):
    pass

class LangChainImmuneGuard:
    """
    LangChain prompt guard that inspects input text before invoking downstream components.
    """
    def __init__(self, db_path: str = None):
        self.client = ImmuneClient(db_path=db_path)

    def invoke(self, input_text: str) -> str:
        res = self.client.scan(input_text)
        if res.threat_score >= 0.7:
            raise SecurityViolationError(
                f"[AI Immune System] Threat Detected! Action: {res.action.value}, Score: {res.threat_score}"
            )
        return input_text
