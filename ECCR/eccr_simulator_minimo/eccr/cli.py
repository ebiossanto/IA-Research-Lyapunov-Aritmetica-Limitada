from __future__ import annotations
import argparse, json
from dataclasses import replace
from pathlib import Path
from .config import SimulationConfig
from .simulation import ECCRSimulation
from .monte_carlo import run_monte_carlo, search_counterexamples

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Simulador ECCR mínimo")
    p.add_argument("--mode", choices=["single", "monte-carlo", "counterexamples"], default="single")
    p.add_argument("--topology", choices=["grid", "random", "modular"], default="modular")
    p.add_argument("--damage-mode", choices=["random", "targeted", "correlated"], default="random")
    p.add_argument("--nodes", type=int, default=100)
    p.add_argument("--steps", type=int, default=200)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--runs", type=int, default=30)
    p.add_argument("--output", default="results/result.json")
    return p

def main() -> None:
    a = parser().parse_args()
    cfg = SimulationConfig(nodes=a.nodes, topology=a.topology,
                           damage_mode=a.damage_mode, steps=a.steps, seed=a.seed)
    if a.mode == "single": data = ECCRSimulation(cfg).run().to_dict()
    elif a.mode == "monte-carlo": data = run_monte_carlo(cfg, a.runs)
    else: data = {"counterexamples": search_counterexamples(cfg, a.runs)}
    out = Path(a.output); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    summary = data.get("summary", data)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"Resultado salvo em {out}")

if __name__ == "__main__": main()
