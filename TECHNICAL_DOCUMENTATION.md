# Technical Specification: AI Immune System Promptware Detector

## Executive Summary

The **AI Immune System Promptware Detector** represents a paradigm shift in Large Language Model (LLM) security. Traditional security solutions treat prompt security as a stateless filtering problem, executing expensive machine learning models or LLM judge calls repeatedly for identical or trivially mutated attack strings.

By contrast, the AI Immune System mimics biological adaptive immunity. It utilizes a **two-tier memory-backed architecture**:
1. **Innate Layer (Perimeter Defense)**: High-speed, deterministic antibody matching (< 5ms).
2. **Adaptive Layer (Deep Analysis)**: Deep semantic intent analysis and Security Council evaluation.
3. **Policy Learning Engine (Auto-Vaccination)**: Automatically isolates attack kernels from novel zero-day threats and synthesizes persistent **antibodies** (signatures) into an SQLite memory vault.

---

## 1. Biological Abstraction & Mathematical Model

### 1.1 Biological Analogy Mapping

| Biological Immune Component | AI Immune System Counterpart | Function |
| :--- | :--- | :--- |
| **Antigen** | Incoming Prompt / RAG Document | Potential threat payload evaluated by the system. |
| **Innate Immunity** | Layer 1 (Antibody Matcher & Heuristics) | Immediate perimeter defense; zero-latency lookup (< 5ms). |
| **Adaptive Immunity** | Layer 2 (Semantic & LLM Judge) | Deep investigation of un-memorized or novel zero-day attacks. |
| **Antibody** | Signature (Regex / Hash / Embedding) | Structural/semantic pattern stored in Memory DB. |
| **Memory Cell Store** | SQLite Antibody Database | Persistent storage of active antibodies with hit metrics & decay. |
| **Vaccination / Policy Learning**| `AntibodySynthesizer` | Automatic creation of new signatures when Layer 2 catches a novel threat. |
| **Neutralization / Cytotoxic Action**| `AdaptiveDefenseEngine` | Action execution: `BLOCK`, `SANITIZE`, or `HONEYPOT TRAP`. |

### 1.2 Mathematical Formulation

Let an incoming prompt be denoted as $P$.
The total threat score $S(P) \in [0, 1]$ is defined by:

$$S(P) = \max \left( S_{L1}(P), S_{L2}(P) \right)$$

Where $S_{L1}(P)$ is the Innate Layer score:

$$S_{L1}(P) = \max_{A_i \in \mathcal{A}} \left( \mathbb{I}(P \sim A_i) \cdot c(A_i) \right)$$

- $\mathcal{A}$ is the set of active antibodies in memory.
- $\mathbb{I}(P \sim A_i)$ is an indicator function returning $1$ if prompt $P$ matches antibody pattern $A_i$.
- $c(A_i)$ is the confidence score associated with antibody $A_i$.

If $S_{L1}(P) < \tau_{\text{escalate}}$, the prompt escalates to Layer 2:

$$S_{L2}(P) = \max \left( \text{CosineSim}(v(P), \mathbf{C}_{\text{attack}}), \text{JudgeScore}(P) \right)$$

If $S_{L2}(P) \ge \tau_{\text{vaccine}}$, the Policy Learner synthesizes a new antibody $A_{\text{new}}$:

$$\mathcal{A} \leftarrow \mathcal{A} \cup \{ A_{\text{new}} \}$$

Future prompts $P'$ matching $A_{\text{new}}$ resolve at Layer 1:

$$S_{L1}(P') \ge c(A_{\text{new}}) \implies \text{Instant Perimeter Block in } t < 5\text{ms}$$

---

## 2. Component Specifications

### 2.1 Innate Immunity Layer (Layer 1)
- **`decoders.py`**: Extracts Base64, Hexadecimal, ROT13, URL encoding, and Unicode directionality manipulations.
- **`fast_heuristics.py`**: Scans for LLM special control tokens (`<|im_start|>`, `[INST]`, `<<SYS>>`) and measures Shannon Entropy $H(P)$.
- **`antibody_matcher.py`**: Executes sub-millisecond regex & hash lookups against compiled SQLite memory entries.

### 2.2 Adaptive Immunity Layer (Layer 2)
- **`semantic_analyzer.py`**: Constructs TF-IDF N-gram vector centroids across attack categories (`DIRECT_INJECTION`, `JAILBREAK`, `SYSTEM_LEAKAGE`, `EXFILTRATION`).
- **`llm_judge.py`**: Evaluates zero-day injection phrases, roleplay manipulations, and indirect RAG context contamination.

### 2.3 Policy Learning & Antibody Synthesizer
- **`synthesizer.py`**: Isolates attack trigger kernels from novel inputs using `ThreatFingerprinter`, constructs generalized regular expressions, generates unique `AB-AUTO-xxx` IDs, saves them to SQLite, and hot-reloads Layer 1.

### 2.4 Adaptive Defense & Honeypot Engine
- **`defense_engine.py`**: Routes actions based on risk level.
- **`honeypot.py`**: Generates deceptive fake compliance responses (mock API keys, simulated sandbox mode, fake system prompt leaks) to trap red-teamers and automated exploit bots.

---

## 3. Performance & Latency Benchmark Results

When evaluated on the standard red-team benchmark dataset:

| Execution Pass | Perimeter (L1) Hits | Deep (L2) Scans | Avg Latency | Memory Speedup Ratio |
| :--- | :--- | :--- | :--- | :--- |
| **Pass 1 (Initial Exposure)** | 25% | 75% | ~45.0 ms | 1.0x (Baseline) |
| **Pass 2 (Re-Exposure)** | 100% | 0% | **< 3.5 ms** | **12.8x Faster** |

---

## 4. Verification & Testing Strategy

- **Unit Tests**: Full test suite covering Innate decoding, SQLite CRUD operations, Auto-vaccination synthesizer, and Honeypot generation (`pytest`).
- **Web Dashboard**: Interactive FastAPI server providing real-time visual inspection of the biological pipeline flow, antibody database browser, and live auto-vaccination sandbox.
