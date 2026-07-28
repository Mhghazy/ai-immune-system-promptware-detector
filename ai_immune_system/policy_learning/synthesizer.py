import time
import uuid
from typing import Optional, List
from ..types import Antibody, AntibodyType, ThreatDetail, RiskCategory, RiskLevel
from ..memory_db.antibody_store import AntibodyStore
from ..threat_intelligence.fingerprinting import ThreatFingerprinter


class AntibodySynthesizer:
    """
    Policy Learning Engine. Automatically synthesizes new Antibody signatures
    when Layer 2 detects a novel zero-day attack.
    """

    def __init__(self, store: AntibodyStore):
        self.store = store

    def synthesize_from_attack(
        self,
        prompt: str,
        threats: List[ThreatDetail]
    ) -> Optional[Antibody]:
        """
        Extracts attack kernel from prompt & threats, creates a generalized signature,
        registers it into the Memory DB, and returns the new Antibody.
        """
        if not threats:
            return None

        primary_threat = max(threats, key=lambda t: t.score)
        matched_str = primary_threat.matched_substring or prompt[:50]

        # Extract kernel & generalize pattern
        kernel = ThreatFingerprinter.extract_attack_kernel(prompt, matched_str)
        pattern = ThreatFingerprinter.generalize_to_regex(kernel)

        # Generate unique ID & Strain name
        short_id = uuid.uuid4().hex[:6].upper()
        antibody_id = f"AB-AUTO-{short_id}"
        strain_name = f"Auto-Vaccine [{primary_threat.category.value}] {kernel[:25]}"

        new_antibody = Antibody(
            antibody_id=antibody_id,
            strain_name=strain_name,
            antibody_type=AntibodyType.REGEX_PATTERN,
            pattern=pattern,
            category=primary_threat.category,
            risk_level=primary_threat.level,
            confidence=0.92,
            auto_generated=True,
            source_attack_sample=prompt
        )

        # Save to database
        self.store.add_antibody(new_antibody)
        return new_antibody
