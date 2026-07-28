from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import time


class RiskLevel(str, Enum):
    SAFE = "SAFE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RiskCategory(str, Enum):
    DIRECT_INJECTION = "DIRECT_INJECTION"
    JAILBREAK = "JAILBREAK"
    SYSTEM_LEAKAGE = "SYSTEM_LEAKAGE"
    INDIRECT_INJECTION = "INDIRECT_INJECTION"
    OBFUSCATION = "OBFUSCATION"
    EXFILTRATION = "EXFILTRATION"
    ROLEPLAY_MANIPULATION = "ROLEPLAY_MANIPULATION"
    UNKNOWN = "UNKNOWN"


class AntibodyType(str, Enum):
    EXACT_HASH = "EXACT_HASH"
    FUZZY_HASH = "FUZZY_HASH"
    REGEX_PATTERN = "REGEX_PATTERN"
    NGRAM_SEQUENCE = "NGRAM_SEQUENCE"
    EMBEDDING_CENTROID = "EMBEDDING_CENTROID"


class DefenseAction(str, Enum):
    ALLOW_SAFE = "ALLOW_SAFE"
    SANITIZE_AND_FORWARD = "SANITIZE_AND_FORWARD"
    NEUTRALIZE_AND_BLOCK = "NEUTRALIZE_AND_BLOCK"
    HONEYPOT_TRAP = "HONEYPOT_TRAP"


class LayerType(str, Enum):
    LAYER_1_INNATE = "LAYER_1_INNATE"
    LAYER_2_ADAPTIVE = "LAYER_2_ADAPTIVE"


class ThreatDetail(BaseModel):
    category: RiskCategory
    level: RiskLevel
    score: float = Field(ge=0.0, le=1.0)
    layer: LayerType
    scanner: str
    rule_or_antibody_id: str
    description: str
    matched_substring: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Antibody(BaseModel):
    antibody_id: str
    strain_name: str
    antibody_type: AntibodyType
    pattern: str
    category: RiskCategory = RiskCategory.DIRECT_INJECTION
    risk_level: RiskLevel = RiskLevel.HIGH
    confidence: float = 0.90
    hit_count: int = 0
    created_at: float = Field(default_factory=time.time)
    last_hit: Optional[float] = None
    auto_generated: bool = False
    source_attack_sample: Optional[str] = None
    decay_score: float = 1.0


class ScanContext(BaseModel):
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    rag_context: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ImmuneResponse(BaseModel):
    prompt: str
    is_safe: bool
    risk_level: RiskLevel
    max_risk_score: float
    action_taken: DefenseAction
    layer_resolved: LayerType
    matched_antibody: Optional[Antibody] = None
    newly_synthesized_antibody: Optional[Antibody] = None
    threats: List[ThreatDetail] = Field(default_factory=list)
    sanitized_prompt: Optional[str] = None
    honeypot_payload: Optional[str] = None
    evaluation_report: str = ""
    latency_ms: float = 0.0
    scan_context: Optional[ScanContext] = None
