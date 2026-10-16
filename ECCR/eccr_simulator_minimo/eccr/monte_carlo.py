from __future__ import annotations
from dataclasses import replace
from statistics import fmean
from .config import SimulationConfig
from .simulation import ECCRSimulation

def run_monte_carlo(config: SimulationConfig, runs: int = 30) -> dict:
    if runs < 1: raise ValueError("runs deve ser >= 1")
    results = []
    for i in range(runs):
        result = ECCRSimulation(replace(config, seed=config.seed + i)).run()
        results.append(result.summary)
    collapsed = [r["collapsed"] for r in results]
    rates = [r["R_star"] for r in results if r["R_star"] != float("inf")]
    return {
        "runs": runs,
        "collapse_probability": sum(collapsed) / runs,
        "mean_R_star": fmean(rates) if rates else None,
        "mean_final_functional_fraction": fmean(r["final_functional_fraction"] for r in results),
        "mean_area_of_functional_loss": fmean(r["area_of_functional_loss"] for r in results),
        "limiar_accuracy": fmean(float(r["limiar_R_star_supported"]) for r in results),
        "individual": results,
    }

def search_counterexamples(base: SimulationConfig, runs_per_case: int = 10) -> list[dict]:
    """Busca casos onde R*>1 colapsa ou R*<=1 não colapsa."""
    from dataclasses import replace
    found = []
    for delay in (0, 2, 5):
        for cost in (0.0, 0.02, 0.08):
            for coupling in (0.0, 0.3, 0.8):
                cfg = replace(base, adaptation_delay=delay, adaptation_cost=cost,
                              neighbor_damage_coupling=coupling)
                mc = run_monte_carlo(cfg, runs_per_case)
                contradictions = [r for r in mc["individual"]
                                  if not r["limiar_R_star_supported"]]
                if contradictions:
                    found.append({"parameters": {"delay": delay, "cost": cost,
                                                  "damage_coupling": coupling},
                                  "contradictions": len(contradictions),
                                  "runs": runs_per_case,
                                  "collapse_probability": mc["collapse_probability"],
                                  "mean_R_star": mc["mean_R_star"]})
    return found
