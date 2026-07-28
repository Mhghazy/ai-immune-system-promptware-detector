from typing import List, Optional, Dict, Any
from ..types import ThreatDetail, RiskCategory, RiskLevel
from .fingerprinting import ThreatFingerprinter


class ThreatProcessor:
    """
    Antigen Processor & Threat Intelligence Analyzer.
    Categorizes threat severity and isolates payload kernels for antibody synthesis.
    """

    @staticmethod
    def process_threats(threats: List[ThreatDetail]) -> Dict[str, Any]:
        if not threats:
            return {"max_score": 0.0, "risk_level": RiskLevel.SAFE, "categories": []}

        max_score = max((t.score for t in threats), default=0.0)
        categories = list(set(t.category for t in threats))
        
        # Primary threat detail (highest score)
        primary_threat = max(threats, key=lambda t: t.score)

        return {
            "max_score": max_score,
            "primary_threat": primary_threat,
            "categories": categories,
            "threat_count": len(threats)
        }
