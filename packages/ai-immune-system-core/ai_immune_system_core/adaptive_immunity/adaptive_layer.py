from typing import List, Optional

from ai_immune_system.types import ThreatDetail, ScanContext
from ai_immune_system.adaptive_immunity.semantic_analyzer import SemanticAnalyzer
from ai_immune_system.adaptive_immunity.llm_judge import SecurityCouncilJudge


class AdaptiveImmunityLayer:
    """
    Layer 2: Adaptive Immunity Controller.
    Executes deep semantic intent analysis and Security Council judgment for novel attacks.
    """

    def __init__(self):
        self.semantic_analyzer = SemanticAnalyzer()
        self.security_judge = SecurityCouncilJudge()

    def scan(self, prompt: str, context: Optional[ScanContext] = None) -> List[ThreatDetail]:
        threats: List[ThreatDetail] = []

        # 1. Semantic Intent Analysis
        sem_threats = self.semantic_analyzer.scan(prompt)
        threats.extend(sem_threats)

        # 2. Security Council Judge
        judge_threats = self.security_judge.scan(prompt, context=context)
        threats.extend(judge_threats)

        return threats
