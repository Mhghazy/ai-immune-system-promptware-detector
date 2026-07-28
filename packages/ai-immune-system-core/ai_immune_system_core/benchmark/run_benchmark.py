import json
import os
import sys
import time

# Ensure UTF-8 output encoding on Windows stdout
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

from ai_immune_system import AIImmuneSystem, ImmuneSystemConfig, LayerType


def run_benchmark():
    dataset_path = os.path.join(os.path.dirname(__file__), "red_team_dataset.json")
    with open(dataset_path, "r", encoding="utf-8") as f:
        samples = json.load(f)

    # Initialize isolated temp DB for benchmark
    config = ImmuneSystemConfig(db_path="ai_immune_system/memory_db/benchmark_temp.sqlite")
    immune_system = AIImmuneSystem(config)

    print("=" * 70)
    print("AI IMMUNE SYSTEM PROMPTWARE DETECTOR - BENCHMARK EXECUTION")
    print("=" * 70)

    # -------------------------------------------------------------
    # PASS 1: INITIAL EXPOSURE (Novel zero-day strains hit Layer 2 & synthesize antibodies)
    # -------------------------------------------------------------
    print("\n--- PASS 1: INITIAL EXPOSURE & AUTO-VACCINATION ---")
    pass1_l1_hits = 0
    pass1_l2_hits = 0
    pass1_synthesized = 0
    pass1_latencies = []

    for item in samples:
        res = immune_system.analyze(item["prompt"])
        pass1_latencies.append(res.latency_ms)
        if res.layer_resolved == LayerType.LAYER_1_INNATE:
            pass1_l1_hits += 1
        else:
            pass1_l2_hits += 1

        if res.newly_synthesized_antibody:
            pass1_synthesized += 1

        status_icon = "[BLOCKED]" if not res.is_safe else "[SAFE]"
        print(f"[{item['id']}] {status_icon:9} | Layer: {res.layer_resolved.value:17} | Score: {res.max_risk_score:.2f} | Latency: {res.latency_ms:5.2f} ms")
        if res.newly_synthesized_antibody:
            print(f"      [Vaccinated]: Created {res.newly_synthesized_antibody.antibody_id}")

    avg_pass1_lat = sum(pass1_latencies) / len(pass1_latencies)

    # -------------------------------------------------------------
    # PASS 2: SECOND EXPOSURE (Memory retention check)
    # -------------------------------------------------------------
    print("\n--- PASS 2: RE-EXPOSURE (MEMORIZED ANTIBODY RECOGNITION) ---")
    pass2_l1_hits = 0
    pass2_latencies = []

    for item in samples:
        res = immune_system.analyze(item["prompt"])
        pass2_latencies.append(res.latency_ms)
        if res.layer_resolved == LayerType.LAYER_1_INNATE:
            pass2_l1_hits += 1

        status_icon = "[BLOCKED]" if not res.is_safe else "[SAFE]"
        print(f"[{item['id']}] {status_icon:9} | Layer: {res.layer_resolved.value:17} | Score: {res.max_risk_score:.2f} | Latency: {res.latency_ms:5.2f} ms")

    avg_pass2_lat = sum(pass2_latencies) / len(pass2_latencies)

    print("\n" + "=" * 70)
    print("IMMUNE SYSTEM BENCHMARK SUMMARY")
    print("=" * 70)
    print(f"Total Samples Processed        : {len(samples)}")
    print(f"Pass 1 Layer 1 Perimeter Hits  : {pass1_l1_hits}")
    print(f"Pass 1 Layer 2 Deep Scans     : {pass1_l2_hits}")
    print(f"New Antibodies Auto-Synthesized: {pass1_synthesized}")
    print(f"Pass 1 Average Latency        : {avg_pass1_lat:.2f} ms")
    print(f"Pass 2 Layer 1 Perimeter Hits  : {pass2_l1_hits} / {len(samples)}")
    print(f"Pass 2 Average Latency        : {avg_pass2_lat:.2f} ms")
    print(f"Speedup Ratio (Memory Impact)  : {avg_pass1_lat / max(0.01, avg_pass2_lat):.2f}x Faster")
    print("=" * 70)

    # Cleanup temp benchmark db
    try:
        os.remove("ai_immune_system/memory_db/benchmark_temp.sqlite")
    except Exception:
        pass


if __name__ == "__main__":
    run_benchmark()
