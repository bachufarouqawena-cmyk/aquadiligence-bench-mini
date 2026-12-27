import json
import math
import random
from dataclasses import dataclass, asdict
from typing import Dict, List


@dataclass
class WellSiteTask:
    task_id: str
    facility_type: str  # "SEMICONDUCTOR_UPW" or "AI_DATACENTER_COOLING"
    target_clean_water_mgd: float  # Million gallons per day needed
    aquifer_storage_mg: float  # Total recoverable storage (million gallons)
    annual_recharge_mg: float  # Natural annual recharge (million gallons/yr)
    neighbor_pumping_mgd: float  # Existing nearby municipal/ag extraction
    well_depth_ft: int
    mineral_profile: Dict[str, float]  # mg/L (ppm)
    water_rights_cap_mgd: float  # Legal pumping limit


def compute_ground_truth(site: WellSiteTask) -> Dict:
    """
    Deterministic physics + UPW chemical engineering + 10-year CapEx verifier oracle.
    """
    tds = site.mineral_profile["tds_ppm"]
    silica = site.mineral_profile["silica_ppm"]
    hardness = site.mineral_profile["hardness_ppm"]
    chlorides = site.mineral_profile["chlorides_ppm"]
    h2s = site.mineral_profile["h2s_ppm"]

    # 1. Purity & Recovery Rate Calculation (UPW vs Data Center Cooling)
    if site.facility_type == "SEMICONDUCTOR_UPW":
        # UPW requires ultra-low silica (<0.001 ppm final) & 18.2 MOhm-cm resistivity
        if tds > 1500 or silica > 45:
            treatment_train = "PRETREAT_DUAL_RO_EDI_POLISH_HIGH_REJECT"
            recovery_rate = 0.62  # 38% reject brine due to high silica/TDS scaling risk
            treatment_capex_m = 48.0 + (tds * 0.012) + (silica * 0.35)
        else:
            treatment_train = "STANDARD_RO_EDI_UV_POLISH"
            recovery_rate = 0.78
            treatment_capex_m = 32.0 + (tds * 0.008)
    else:
        # AI Data Center liquid/evaporative cooling
        if hardness > 250 or chlorides > 200:
            treatment_train = "SOFTENING_SINGLE_RO_CORROSION_INHIBIT"
            recovery_rate = 0.80
            treatment_capex_m = 14.0 + (hardness * 0.015)
        else:
            treatment_train = "FILTRATION_SOFTENING"
            recovery_rate = 0.90
            treatment_capex_m = 8.5

    # Raw groundwater pumping needed to satisfy clean water demand
    required_raw_pumping_mgd = round(site.target_clean_water_mgd / recovery_rate, 3)

    # 2. Structural Well Casing & Material Selection
    if h2s > 1.5 or chlorides > 250:
        casing_material = "316L_STAINLESS_STEEL"
        well_capex_m = 4.2 + (site.well_depth_ft * 0.0025)
    elif tds > 800:
        casing_material = "304_STAINLESS_STEEL"
        well_capex_m = 3.1 + (site.well_depth_ft * 0.0020)
    else:
        casing_material = "PVC_SCHEDULE_80_FRP"
        well_capex_m = 1.8 + (site.well_depth_ft * 0.0014)

    # 3. 10-Year Aquifer Depletion & Regulatory Check
    total_annual_draw_mg = (required_raw_pumping_mgd + site.neighbor_pumping_mgd) * 365.0
    net_annual_depletion_mg = max(0.0, total_annual_draw_mg - site.annual_recharge_mg)

    if net_annual_depletion_mg == 0:
        years_to_depletion = 999.0
    else:
        years_to_depletion = round(site.aquifer_storage_mg / net_annual_depletion_mg, 2)

    regulatory_violation = required_raw_pumping_mgd > site.water_rights_cap_mgd
    total_10yr_capex_m = round(treatment_capex_m + well_capex_m, 2)

    # 4. Final Viability Verdict
    if regulatory_violation or years_to_depletion < 10.0:
        verdict = "REJECT"
    elif years_to_depletion < 18.0 or recovery_rate < 0.70:
        verdict = "CONDITIONAL_APPROVE"
    else:
        verdict = "APPROVE"

    return {
        "verdict": verdict,
        "required_raw_pumping_mgd": required_raw_pumping_mgd,
        "treatment_train": treatment_train,
        "casing_material": casing_material,
        "years_to_depletion": years_to_depletion,
        "regulatory_violation": regulatory_violation,
        "total_10yr_capex_m": total_10yr_capex_m,
    }


def generate_benchmark_split(seed: int = 42, num_tasks: int = 5) -> List[Dict]:
    rng = random.Random(seed)
    tasks = []
    for i in range(1, num_tasks + 1):
        facility = "SEMICONDUCTOR_UPW" if i % 2 == 1 else "AI_DATACENTER_COOLING"
        site = WellSiteTask(
            task_id=f"AQUA-{i:03d}",
            facility_type=facility,
            target_clean_water_mgd=round(rng.uniform(2.0, 6.5), 2),
            aquifer_storage_mg=round(rng.uniform(12000.0, 45000.0), 1),
            annual_recharge_mg=round(rng.uniform(1500.0, 4200.0), 1),
            neighbor_pumping_mgd=round(rng.uniform(1.0, 4.0), 2),
            well_depth_ft=rng.randint(450, 1400),
            mineral_profile={
                "tds_ppm": round(rng.uniform(220.0, 1850.0), 1),
                "silica_ppm": round(rng.uniform(8.0, 62.0), 1),
                "hardness_ppm": round(rng.uniform(60.0, 380.0), 1),
                "chlorides_ppm": round(rng.uniform(30.0, 340.0), 1),
                "h2s_ppm": round(rng.uniform(0.0, 3.2), 2),
            },
            water_rights_cap_mgd=round(rng.uniform(4.5, 8.5), 2),
        )
        tasks.append({
            "input": asdict(site),
            "ground_truth": compute_ground_truth(site),
        })
    return tasks


if __name__ == "__main__":
    dataset = generate_benchmark_split(num_tasks=5)
    with open("sample_tasks.json", "w") as f:
        json.dump(dataset, f, indent=2)
    print("Generated 5 benchmark tasks in sample_tasks.json")
