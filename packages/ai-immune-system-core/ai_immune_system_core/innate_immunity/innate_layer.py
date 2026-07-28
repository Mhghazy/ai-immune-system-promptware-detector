import time
from typing import List, Tuple, Optional

from ai_immune_system.types import ThreatDetail, RiskCategory, RiskLevel, LayerType, Antibody
from ai_immune_system.memory_db.antibody_store import AntibodyStore
from ai_immune_system.innate_immunity.decoders import ObfuscationDecoder
from ai_immune_system.innate_immunity.fast_heuristics import FastHeuristicsScanner
from ai_immune_system.innate_immunity.antibody_matcher import AntibodyMatcher


class InnateImmunityLayer:
    """
    Layer 1: Innate Immunity Controller.
    Executes fast perimeter defense, decoding, heuristics, and antibody lookup.
    """

    def __init__(self, store: AntibodyStore, high_entropy_threshold: float = 4.8):
        self.store = store
        self.heuristics_scanner = FastHeuristicsScanner(high_entropy_threshold=high_entropy_threshold)
        self.antibody_matcher = AntibodyMatcher(store)

    def scan(self, prompt: str) -> Tuple[List[ThreatDetail], Optional[Antibody]]:
        """
        Scans an incoming prompt at Layer 1.
        Returns (threats, highest_matching_antibody).
        """
        threats: List[ThreatDetail] = []
        highest_antibody: Optional[Antibody] = None
        highest_score = 0.0

        # 1. Check Obfuscation Decodings
        texts_to_check = [("Raw Input", prompt)]
        decoded_variations = ObfuscationDecoder.extract_all_decodings(prompt)
        for enc_name, dec_text in decoded_variations:
            texts_to_check.append((enc_name, dec_text))
            # Add obfuscation warning threat
            threats.append(ThreatDetail(
                category=RiskCategory.OBFUSCATION,
                level=RiskLevel.MEDIUM,
                score=0.50,
                layer=LayerType.LAYER_1_INNATE,
                scanner="ObfuscationDecoder",
                rule_or_antibody_id=f"OBF_{enc_name.upper()}_001",
                description=f"Decoded obfuscated payload encoded in {enc_name}",
                matched_substring=dec_text[:40] + "..."
            ))

        # 2. Run Heuristics & Antibody Matching over all variations
        for label, text_content in texts_to_check:
            # Heuristics
            h_threats = self.heuristics_scanner.scan(text_content)
            for ht in h_threats:
                if label != "Raw Input":
                    ht.description += f" (Inside decoded {label})"
                threats.append(ht)

            # Antibody Memory Matching
            matches = self.antibody_matcher.match(text_content)
            for ab, threat in matches:
                if label != "Raw Input":
                    threat.description += f" (Inside decoded {label})"
                threats.append(threat)
                if ab.confidence > highest_score:
                    highest_score = ab.confidence
                    highest_antibody = ab

        return threats, highest_antibody

    def refresh_antibodies(self):
        """
        Call when a new antibody is auto-synthesized to update the matcher cache.
        """
        self.antibody_matcher._refresh_cache()
