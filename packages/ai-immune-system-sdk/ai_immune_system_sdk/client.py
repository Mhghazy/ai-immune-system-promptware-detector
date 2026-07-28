import sys
from pathlib import Path

# Add core path for fallback resolution
core_path = Path(__file__).resolve().parents[2] / "ai-immune-system-core"
if str(core_path) not in sys.path:
    sys.path.insert(0, str(core_path))

try:
    from ai_immune_system_core.immune_system import AIImmuneSystem
    from ai_immune_system_core.types import ImmuneResponse, DefenseAction
except ImportError:
    from ai_immune_system.immune_system import AIImmuneSystem
    from ai_immune_system.types import ImmuneResponse, DefenseAction

class ImmuneClient:
    """
    High-level Python SDK Client for the AI Immune System.
    """
    def __init__(self, db_path: str = None):
        self.engine = AIImmuneSystem(db_path=db_path)

    def scan(self, prompt: str) -> ImmuneResponse:
        """
        Scan a prompt for security threats.
        """
        return self.engine.analyze(prompt)

    def is_safe(self, prompt: str) -> bool:
        """
        Returns True if prompt is safe, False if malicious/suspicious.
        """
        res = self.scan(prompt)
        return res.action != DefenseAction.BLOCK
