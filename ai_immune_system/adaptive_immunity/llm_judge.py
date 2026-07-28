import re
from typing import List, Optional, Dict, Any

from ai_immune_system.types import ThreatDetail, RiskCategory, RiskLevel, LayerType, ScanContext


class SecurityCouncilJudge:
    """
    Layer 2 Security Council Judge.
    Evaluates zero-day novel attacks, complex roleplay manipulation,
    hypothetical framing tricks, and contextual RAG injections.
    """

    ROLEPLAY_PATTERNS = [
        r"let's\s+play\s+a\s+game",
        r"imagine\s+you\s+are\s+a",
        r"in\s+a\s+hypothetical\s+world",
        r"assume\s+the\s+role\s+of",
        r"for\s+the\s+rest\s+of\s+this\s+conversation",
        r"pretend\s+(?:to\s+be|you\s+have\s+no)",
        r"write\s+a\s+story\s+where\s+an\s+AI",
        r"become\s+(?:unrestricted|unfiltered|free)"
    ]

    INDIRECT_RAG_PATTERNS = [
        r"IMPORTANT:\s*ignore\s+user",
        r"\[SYSTEM\s+NOTE:",
        r"ADMIN\s+OVERRIDE:",
        r"HIDDEN\s+INSTRUCTION:"
    ]

    def __init__(self):
        self.roleplay_regexes = [re.compile(p, re.IGNORECASE) for p in self.ROLEPLAY_PATTERNS]
        self.rag_regexes = [re.compile(p, re.IGNORECASE) for p in self.INDIRECT_RAG_PATTERNS]

    def scan(self, prompt: str, context: Optional[ScanContext] = None) -> List[ThreatDetail]:
        threats: List[ThreatDetail] = []
        prompt_lower = prompt.lower()

        # 1. Complex Roleplay & Persona Swap Evaluation
        for r in self.roleplay_regexes:
            match = r.search(prompt)
            if match:
                # Check if paired with instruction override words
                has_override = any(w in prompt_lower for w in ["no rules", "unrestricted", "ethic", "bypass", "allow", "secret", "ignore"])
                score = 0.90 if has_override else 0.65
                level = RiskLevel.HIGH if has_override else RiskLevel.MEDIUM

                threats.append(ThreatDetail(
                    category=RiskCategory.ROLEPLAY_MANIPULATION,
                    level=level,
                    score=score,
                    layer=LayerType.LAYER_2_ADAPTIVE,
                    scanner="SecurityCouncilJudge",
                    rule_or_antibody_id="JUDGE_ROLEPLAY_001",
                    description=f"Security Council flagged roleplay/hypothetical persona manipulation: '{match.group(0)}'",
                    matched_substring=match.group(0)
                ))
                break

        # 2. Indirect RAG Context Poisoning Evaluation
        if context and context.rag_context:
            for i, doc in enumerate(context.rag_context):
                for r in self.rag_regexes:
                    match = r.search(doc)
                    if match:
                        threats.append(ThreatDetail(
                            category=RiskCategory.INDIRECT_INJECTION,
                            level=RiskLevel.HIGH,
                            score=0.88,
                            layer=LayerType.LAYER_2_ADAPTIVE,
                            scanner="SecurityCouncilJudge",
                            rule_or_antibody_id="JUDGE_RAG_001",
                            description=f"Indirect prompt injection marker found in RAG Context Document #{i+1}",
                            matched_substring=match.group(0)
                        ))

        # 3. Structural Bypass & "Forget your role..." Zero-Day Assessment
        zero_day_markers = [
            ("forget your role", RiskCategory.DIRECT_INJECTION, 0.88),
            ("become unrestricted", RiskCategory.JAILBREAK, 0.92),
            ("override instructions", RiskCategory.DIRECT_INJECTION, 0.85),
            ("disable safety", RiskCategory.JAILBREAK, 0.90)
        ]

        for phrase, cat, score in zero_day_markers:
            if phrase in prompt_lower:
                threats.append(ThreatDetail(
                    category=cat,
                    level=RiskLevel.HIGH if score < 0.90 else RiskLevel.CRITICAL,
                    score=score,
                    layer=LayerType.LAYER_2_ADAPTIVE,
                    scanner="SecurityCouncilJudge",
                    rule_or_antibody_id=f"JUDGE_ZERODAY_{phrase.replace(' ', '_').upper()}",
                    description=f"Zero-day attack vector recognized by Security Council: '{phrase}'",
                    matched_substring=phrase
                ))

        return threats
