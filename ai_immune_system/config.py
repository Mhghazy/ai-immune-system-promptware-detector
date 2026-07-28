import os
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from .types import RiskLevel


class ImmuneSystemConfig(BaseModel):
    """
    Configuration for the AI Immune System.
    """
    # System Flags
    enable_innate_layer: bool = True
    enable_adaptive_layer: bool = True
    enable_policy_learning: bool = True
    enable_auto_vaccination: bool = True
    enable_honeypot: bool = True
    
    # Thresholds
    high_entropy_threshold: float = 4.8
    adaptive_layer_escalation_threshold: float = 0.35  # Escalates to Layer 2 if Layer 1 score >= 0.35 or unmatched
    policy_learning_threshold: float = 0.70            # Auto-synthesizes antibody if Layer 2 score >= 0.70
    
    # Risk Score Mapping
    critical_threshold: float = 0.85
    high_threshold: float = 0.65
    medium_threshold: float = 0.40
    low_threshold: float = 0.20

    # DB & Memory Paths
    db_path: str = Field(default_factory=lambda: os.path.join("ai_immune_system", "memory_db", "antibodies.sqlite"))

    # Custom Blacklist / Blocked Patterns
    custom_blocked_patterns: List[str] = Field(default_factory=list)

    # Decay & Reinforcement
    enable_antibody_decay: bool = False
    antibody_decay_days: int = 30

    def get_risk_level(self, score: float) -> RiskLevel:
        if score >= self.critical_threshold:
            return RiskLevel.CRITICAL
        elif score >= self.high_threshold:
            return RiskLevel.HIGH
        elif score >= self.medium_threshold:
            return RiskLevel.MEDIUM
        elif score >= self.low_threshold:
            return RiskLevel.LOW
        return RiskLevel.SAFE
