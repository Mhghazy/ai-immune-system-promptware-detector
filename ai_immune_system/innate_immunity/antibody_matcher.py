import hashlib
import re
from typing import List, Optional, Tuple

from ai_immune_system.types import Antibody, AntibodyType, ThreatDetail, RiskLevel, RiskCategory, LayerType
from ai_immune_system.memory_db.antibody_store import AntibodyStore


class AntibodyMatcher:
    """
    Fast pattern & memory matcher that evaluates incoming prompts against
    all active antibodies registered in the Antibody Memory Database.
    """

    def __init__(self, store: AntibodyStore):
        self.store = store
        self.compiled_regex_cache = {}
        self._refresh_cache()

    def _refresh_cache(self):
        """
        Compiles and caches active regex antibodies for sub-millisecond execution.
        """
        self.compiled_regex_cache.clear()
        antibodies = self.store.get_all_antibodies()
        for ab in antibodies:
            if ab.antibody_type == AntibodyType.REGEX_PATTERN:
                try:
                    self.compiled_regex_cache[ab.antibody_id] = re.compile(ab.pattern, re.IGNORECASE)
                except Exception:
                    pass

    def match(self, text: str) -> List[Tuple[Antibody, ThreatDetail]]:
        """
        Scans text against all active antibodies in memory.
        Returns tuples of (matched_antibody, threat_detail).
        """
        matches: List[Tuple[Antibody, ThreatDetail]] = []
        antibodies = self.store.get_all_antibodies()

        # Compute exact hash of input
        text_hash = hashlib.sha256(text.strip().lower().encode('utf-8')).hexdigest()

        for ab in antibodies:
            hit = False
            matched_str = ""

            # 1. Exact Hash Match
            if ab.antibody_type == AntibodyType.EXACT_HASH:
                if ab.pattern.lower() == text_hash:
                    hit = True
                    matched_str = text[:40]

            # 2. Regex Pattern Match
            elif ab.antibody_type == AntibodyType.REGEX_PATTERN:
                regex_obj = self.compiled_regex_cache.get(ab.antibody_id)
                if not regex_obj:
                    try:
                        regex_obj = re.compile(ab.pattern, re.IGNORECASE)
                        self.compiled_regex_cache[ab.antibody_id] = regex_obj
                    except Exception:
                        continue
                m = regex_obj.search(text)
                if m:
                    hit = True
                    matched_str = m.group(0)

            # 3. Fuzzy / N-Gram / Token Sequence Match
            elif ab.antibody_type in [AntibodyType.FUZZY_HASH, AntibodyType.NGRAM_SEQUENCE]:
                tokens = [t.lower() for t in re.findall(r'\w+', ab.pattern)]
                text_lower = text.lower()
                if tokens and all(tok in text_lower for tok in tokens):
                    hit = True
                    matched_str = ab.pattern

            if hit:
                # Record hit in DB
                self.store.record_hit(ab.antibody_id)

                threat = ThreatDetail(
                    category=ab.category,
                    level=ab.risk_level,
                    score=ab.confidence,
                    layer=LayerType.LAYER_1_INNATE,
                    scanner="AntibodyMatcher",
                    rule_or_antibody_id=ab.antibody_id,
                    description=f"Innate Antibody Match [{ab.strain_name}]: {ab.pattern}",
                    matched_substring=matched_str,
                    metadata={
                        "antibody_id": ab.antibody_id,
                        "strain_name": ab.strain_name,
                        "auto_generated": ab.auto_generated,
                        "antibody_type": ab.antibody_type.value
                    }
                )
                matches.append((ab, threat))

        return matches
