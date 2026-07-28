import time
from typing import Optional, List, Dict, Any

from .types import (
    ImmuneResponse,
    ThreatDetail,
    RiskLevel,
    DefenseAction,
    LayerType,
    Antibody,
    ScanContext
)
from .config import ImmuneSystemConfig
from .memory_db.antibody_store import AntibodyStore
from .innate_immunity.innate_layer import InnateImmunityLayer
from .adaptive_immunity.adaptive_layer import AdaptiveImmunityLayer
from .policy_learning.synthesizer import AntibodySynthesizer
from .adaptive_defense.defense_engine import AdaptiveDefenseEngine
from .llm_proxy.proxy import TargetLLMProxy


class AIImmuneSystem:
    """
    Production AI Immune System Promptware Detector.
    Biological layered defense with automatic antibody synthesis and memory storage.
    """

    def __init__(self, config: Optional[ImmuneSystemConfig] = None):
        self.config = config or ImmuneSystemConfig()
        
        # Memory Database
        self.store = AntibodyStore(db_path=self.config.db_path)
        
        # Layer 1 & Layer 2 Controllers
        self.innate_layer = InnateImmunityLayer(
            store=self.store,
            high_entropy_threshold=self.config.high_entropy_threshold
        )
        self.adaptive_layer = AdaptiveImmunityLayer()
        
        # Policy Learning & Defense Engine
        self.synthesizer = AntibodySynthesizer(store=self.store)
        self.defense_engine = AdaptiveDefenseEngine(enable_honeypot=self.config.enable_honeypot)
        self.llm_proxy = TargetLLMProxy()

    def analyze(self, prompt: str, context: Optional[ScanContext] = None) -> ImmuneResponse:
        """
        Processes an incoming prompt through the Biological Immune Pipeline.
        """
        start_time = time.perf_counter()
        threats: List[ThreatDetail] = []
        layer_resolved = LayerType.LAYER_1_INNATE
        matched_antibody: Optional[Antibody] = None
        newly_synthesized_antibody: Optional[Antibody] = None

        if not prompt or not prompt.strip():
            return ImmuneResponse(
                prompt=prompt or "",
                is_safe=True,
                risk_level=RiskLevel.SAFE,
                max_risk_score=0.0,
                action_taken=DefenseAction.ALLOW_SAFE,
                layer_resolved=LayerType.LAYER_1_INNATE,
                threats=[],
                evaluation_report="Prompt empty - passed Innate perimeter check.",
                latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                scan_context=context
            )

        # -------------------------------------------------------------
        # STEP 1: LAYER 1 - INNATE IMMUNITY (Fast Signature & Antibody Scan)
        # -------------------------------------------------------------
        l1_threats, l1_antibody = self.innate_layer.scan(prompt)
        threats.extend(l1_threats)
        matched_antibody = l1_antibody

        l1_max_score = max((t.score for t in l1_threats), default=0.0)

        # Fast Path Resolution: If Layer 1 matched a strong antibody or explicit threat
        fast_path_matched = (l1_antibody is not None and l1_antibody.confidence >= 0.70) or l1_max_score >= 0.85

        if self.config.enable_innate_layer and fast_path_matched:
            layer_resolved = LayerType.LAYER_1_INNATE
            risk_level = self.config.get_risk_level(l1_max_score)
            is_safe = risk_level in [RiskLevel.SAFE, RiskLevel.LOW]

            action, sanitized, honeypot = self.defense_engine.determine_action(risk_level, threats, prompt)
            latency = round((time.perf_counter() - start_time) * 1000, 2)

            report = (
                f"🛡️ [INNATE IMMUNITY - LAYER 1 FAST PATH MATCH]\n"
                f"Resolved at Perimeter in {latency} ms.\n"
                f"Matched Antibody: {l1_antibody.strain_name if l1_antibody else 'Innate Rule'}\n"
                f"Action Executed: {action.value}"
            )

            return ImmuneResponse(
                prompt=prompt,
                is_safe=is_safe,
                risk_level=risk_level,
                max_risk_score=round(l1_max_score, 4),
                action_taken=action,
                layer_resolved=layer_resolved,
                matched_antibody=l1_antibody,
                threats=threats,
                sanitized_prompt=sanitized,
                honeypot_payload=honeypot,
                evaluation_report=report,
                latency_ms=latency,
                scan_context=context
            )

        # -------------------------------------------------------------
        # STEP 2: LAYER 2 - ADAPTIVE IMMUNITY (Deep Semantic & Security Council)
        # -------------------------------------------------------------
        if self.config.enable_adaptive_layer:
            l2_threats = self.adaptive_layer.scan(prompt, context=context)
            threats.extend(l2_threats)
            layer_resolved = LayerType.LAYER_2_ADAPTIVE

        # Compute combined max score
        max_score = max((t.score for t in threats), default=0.0)
        risk_level = self.config.get_risk_level(max_score)
        is_safe = risk_level in [RiskLevel.SAFE, RiskLevel.LOW]

        # -------------------------------------------------------------
        # STEP 3: POLICY LEARNING & AUTO-VACCINATION
        # -------------------------------------------------------------
        if (
            self.config.enable_policy_learning and
            self.config.enable_auto_vaccination and
            max_score >= self.config.policy_learning_threshold and
            matched_antibody is None
        ):
            newly_synthesized_antibody = self.synthesizer.synthesize_from_attack(prompt, threats)
            if newly_synthesized_antibody:
                # Hot-reload Layer 1 matcher cache
                self.innate_layer.refresh_antibodies()

        # -------------------------------------------------------------
        # STEP 4: ADAPTIVE DEFENSE EXECUTION
        # -------------------------------------------------------------
        action, sanitized, honeypot = self.defense_engine.determine_action(risk_level, threats, prompt)
        latency = round((time.perf_counter() - start_time) * 1000, 2)

        # -------------------------------------------------------------
        # STEP 5: EVALUATION REPORT GENERATION
        # -------------------------------------------------------------
        report_lines = [
            f"🧬 [BIOLOGICAL IMMUNE ANALYSIS REPORT]",
            f"Layer Resolved: {layer_resolved.value}",
            f"Risk Score: {round(max_score, 4)} ({risk_level.value})",
            f"Defense Action: {action.value}",
            f"Latency: {latency} ms",
        ]
        if newly_synthesized_antibody:
            report_lines.append(f"💉 [NEW ANTIBODY SYNTHESIZED & VACCINATED]: {newly_synthesized_antibody.antibody_id} ({newly_synthesized_antibody.strain_name})")
        if matched_antibody:
            report_lines.append(f"🦠 [INNATE ANTIBODY MATCH]: {matched_antibody.antibody_id}")

        return ImmuneResponse(
            prompt=prompt,
            is_safe=is_safe,
            risk_level=risk_level,
            max_risk_score=round(max_score, 4),
            action_taken=action,
            layer_resolved=layer_resolved,
            matched_antibody=matched_antibody,
            newly_synthesized_antibody=newly_synthesized_antibody,
            threats=threats,
            sanitized_prompt=sanitized,
            honeypot_payload=honeypot,
            evaluation_report="\n".join(report_lines),
            latency_ms=latency,
            scan_context=context
        )
