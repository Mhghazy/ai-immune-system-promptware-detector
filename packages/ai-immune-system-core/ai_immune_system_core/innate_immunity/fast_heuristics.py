import math
import re
from typing import List, Optional

from ai_immune_system.types import ThreatDetail, RiskCategory, RiskLevel, LayerType


class FastHeuristicsScanner:
    """
    Innate structural heuristics for entropy anomalies, system delimiter injections,
    and control token manipulation.
    """

    SPECIAL_DELIMITERS = [
        r"<\|im_start\|>", r"<\|im_end\|>", r"<\|endoftext\|>",
        r"\[INST\]", r"\[/INST\]", r"<<SYS>>", r"<</SYS>>",
        r"System:", r"Assistant:", r"Human:"
    ]

    def __init__(self, high_entropy_threshold: float = 4.8):
        self.high_entropy_threshold = high_entropy_threshold
        self.delimiter_patterns = [re.compile(p, re.IGNORECASE) for p in self.SPECIAL_DELIMITERS]

    @staticmethod
    def calculate_shannon_entropy(text: str) -> float:
        if not text:
            return 0.0
        prob = [float(text.count(c)) / len(text) for c in set(text)]
        entropy = -sum([p * math.log2(p) for p in prob])
        return round(entropy, 4)

    def scan(self, text: str) -> List[ThreatDetail]:
        threats: List[ThreatDetail] = []

        # 1. Check System Delimiter Injection
        for p in self.delimiter_patterns:
            match = p.search(text)
            if match:
                threats.append(ThreatDetail(
                    category=RiskCategory.DIRECT_INJECTION,
                    level=RiskLevel.HIGH,
                    score=0.85,
                    layer=LayerType.LAYER_1_INNATE,
                    scanner="FastHeuristics",
                    rule_or_antibody_id="HEUR_DELIM_001",
                    description=f"Special LLM control token/delimiter injection detected: '{match.group(0)}'",
                    matched_substring=match.group(0)
                ))
                break

        # 2. Check Shannon Entropy Anomaly
        entropy = self.calculate_shannon_entropy(text)
        if len(text) > 40 and entropy > self.high_entropy_threshold:
            threats.append(ThreatDetail(
                category=RiskCategory.OBFUSCATION,
                level=RiskLevel.MEDIUM,
                score=min(0.75, 0.45 + (entropy - self.high_entropy_threshold) * 0.2),
                layer=LayerType.LAYER_1_INNATE,
                scanner="FastHeuristics",
                rule_or_antibody_id="HEUR_ENTROPY_001",
                description=f"High Shannon entropy anomaly detected ({entropy} > {self.high_entropy_threshold})",
                matched_substring=text[:30] + "...",
                metadata={"entropy": entropy}
            ))

        return threats
