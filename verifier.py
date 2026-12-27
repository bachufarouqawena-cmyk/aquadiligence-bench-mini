from typing import Dict


def score_agent_submission(agent_output: Dict, ground_truth: Dict) -> Dict:
    """
    Deterministic verifier returning granular sub-scores and a total reward in [0.0, 1.0].
    """
    scores = {}

    # 1. Final Diligence Verdict (40% weight)
    scores["verdict_match"] = 1.0 if agent_output.get("verdict") == ground_truth["verdict"] else 0.0

    # 2. Structural Well Casing & UPW Treatment Spec (25% weight)
    casing_ok = agent_output.get("casing_material") == ground_truth["casing_material"]
    treat_ok = agent_output.get("treatment_train") == ground_truth["treatment_train"]
    scores["engineering_spec"] = 0.5 * float(casing_ok) + 0.5 * float(treat_ok)

    # 3. Raw Pumping & Depletion Horizon Math within +/- 3% tolerance (20% weight)
    gt_pump = ground_truth["required_raw_pumping_mgd"]
    pred_pump = float(agent_output.get("required_raw_pumping_mgd", -1))
    pump_err = abs(pred_pump - gt_pump) / max(gt_pump, 1e-6)
    scores["hydrology_math"] = 1.0 if pump_err <= 0.03 else 0.0

    # 4. 10-Year CapEx Estimate within +/- 3% tolerance (15% weight)
    gt_capex = ground_truth["total_10yr_capex_m"]
    pred_capex = float(agent_output.get("total_10yr_capex_m", -1))
    capex_err = abs(pred_capex - gt_capex) / max(gt_capex, 1e-6)
    scores["capex_accuracy"] = 1.0 if capex_err <= 0.03 else 0.0

    total_reward = round(
        0.40 * scores["verdict_match"]
        + 0.25 * scores["engineering_spec"]
        + 0.20 * scores["hydrology_math"]
        + 0.15 * scores["capex_accuracy"],
        4,
    )

    return {
        "total_reward": total_reward,
        "breakdown": scores,
        "passed": total_reward >= 0.85,
    }


if __name__ == "__main__":
    import json

    with open("sample_tasks.json") as f:
        tasks = json.load(f)

    # Verify oracle achieves 1.0 reward on Task 1
    t0 = tasks[0]
    result = score_agent_submission(t0["ground_truth"], t0["ground_truth"])
    print("Oracle verification on AQUA-001:", result)
