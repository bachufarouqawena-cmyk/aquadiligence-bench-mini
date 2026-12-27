# aquadiligence-bench-mini
A verifiable reinforcement learning RL environment  and Benchmark for industrial water infrastructure and capital due diligence.

# AquaDiligence-Bench (Mini Prototype)

**A Verifiable RL Environment and Benchmark for Industrial Water, Ultra-Pure Water (UPW), and Infrastructure Capital Due Diligence.**

`AquaDiligence-Bench` evaluates whether frontier AI agents can perform end-to-end technical and financial due diligence for water-intensive facilities—specifically **semiconductor fabrication plants** (requiring 18.2 MΩ·cm Ultra-Pure Water) and **hyperscale AI data centers** (requiring low-scaling cooling water).

---

## Why This Matters

Semiconductor fabs and AI data centers fail financially and operationally when sited over depleting aquifers or incompatible groundwater chemistry:
- **Water Purity Drives Extraction Volume:** High raw Total Dissolved Solids (TDS) and reactive silica force multi-pass Reverse Osmosis (RO) + Electrodeionization (EDI) trains with lower recovery rates (e.g., 62% vs. 78%), requiring the facility to pump *more* raw groundwater per gallon of usable UPW.
- **Mineral Chemistry Governs Well Engineering:** Elevated chlorides or hydrogen sulfide (H₂S) corrode standard PVC/304 casings, requiring 316L stainless steel structural specs and higher CapEx.
- **Coupled Physics + Finance:** An agent cannot predict 10-year site viability without coupling geochemistry, recovery ratios, neighboring well interference, and municipal water-rights caps.

---

## Repository Structure
```text
aquadiligence-bench-mini/
├── simulator.py       # Parametric aquifer, UPW chemistry & CapEx ground-truth generator
├── verifier.py        # Deterministic Python reward scorer (0.0 to 1.0)
├── run_baseline.py    # Zero-shot LLM agent evaluation harness (OpenAI-compatible API)
├── sample_tasks.json  # 5 generated pilot tasks with deterministic ground-truth labels
└── README.md

---
##Planned Full 6-Month Architecture

System Architecture v1.0
aquadiligence-bench-mini/
│
├── README.md
├── requirements.txt
│
├── simulator.py
├── verifier.py
│
├── agent/
│   ├── __init__.py
│   ├── reasoning.py
│   ├── planner.py
│   ├── decision_engine.py
│   └── report_generator.py
│
├── knowledge_base/
│   ├── hydrology/
│   ├── chemistry/
│   ├── engineering/
│   ├── finance/
│   └── regulations/
│
├── tools/
│   ├── hydrology.py
│   ├── water_chemistry.py
│   ├── treatment.py
│   ├── well_engineering.py
│   ├── capex.py
│   └── regulatory.py
│
├── data/
│   ├── public/
│   │   └── scenarios.json
│   └── schemas/
│       ├── input_schema.json
│       └── output_schema.json
│
├── evaluation/
│   ├── scoring.py
│   └── metrics.py
│
└── tests/
    ├── test_simulator.py
    ├── test_verifier.py
    └── test_agent.py
