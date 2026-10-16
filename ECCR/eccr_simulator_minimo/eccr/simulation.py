from __future__ import annotations
from dataclasses import dataclass, asdict
from collections import deque
from statistics import fmean
import json, random
from pathlib import Path
from .config import SimulationConfig
from .events import Event
from .topology import build_topology, Adjacency
from .metrics import linear_rate, recovery_time, area_of_loss, gini, EPS

@dataclass
class SimulationResult:
    config: dict
    summary: dict
    timeseries: list[dict]
    events: list[dict]

    def to_dict(self) -> dict:
        return asdict(self)

    def save_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2,
                                         ensure_ascii=False), encoding="utf-8")

class ECCRSimulation:
    """Simulador discreto de dano, cascata, adaptação, custo e atraso."""
    def __init__(self, config: SimulationConfig):
        config.validate()
        self.c = config
        self.rng = random.Random(config.seed)
        self.graph: Adjacency = build_topology(
            config.topology, config.nodes, config.edge_probability,
            config.modules, config.inter_module_probability, self.rng)
        self.health = [config.initial_health] * config.nodes
        self.resource = config.resource_budget
        self.pending: deque[tuple[int, int, float]] = deque()
        self.events: list[Event] = []
        self.series: list[dict] = []
        self.initial_degrees = [len(x) for x in self.graph]

    def _choose_damage_nodes(self) -> list[int]:
        c, rng = self.c, self.rng
        if c.damage_mode == "random":
            return [i for i in range(c.nodes) if rng.random() < c.damage_probability]
        count = max(1, round(c.nodes * c.damage_probability))
        if c.damage_mode == "targeted":
            return sorted(range(c.nodes), key=lambda i: len(self.graph[i]), reverse=True)[:count]
        # correlated: escolhe uma semente e espalha a seleção em sua vizinhança.
        seed = rng.randrange(c.nodes)
        pool = [seed] + sorted(self.graph[seed])
        if len(pool) < count:
            pool += [i for i in range(c.nodes) if i not in pool]
        return pool[:count]

    def _damage_phase(self, step: int) -> float:
        targets = self._choose_damage_nodes()
        before = sum(self.health)
        snapshot = self.health[:]
        for i in targets:
            neighbor_deficit = (fmean(1.0 - snapshot[j] for j in self.graph[i])
                                if self.graph[i] else 0.0)
            amount = self.c.damage_intensity * (1.0 + self.c.neighbor_damage_coupling * neighbor_deficit)
            old = self.health[i]
            self.health[i] = max(0.0, old - amount)
            actual = old - self.health[i]
            if actual > 0:
                self.events.append(Event(step, "damage", i, actual, self.c.damage_mode))
        return max(0.0, before - sum(self.health))

    def _schedule_adaptation(self, step: int) -> None:
        c = self.c
        for i, h in enumerate(self.health):
            if h >= 1.0 or self.resource <= 0: continue
            support = (fmean(self.health[j] for j in self.graph[i]) if self.graph[i] else 0.0)
            p = min(1.0, c.adaptation_probability * (1.0 + c.neighbor_adaptation_coupling * support))
            if self.rng.random() < p:
                due = step + c.adaptation_delay
                self.pending.append((due, i, c.adaptation_intensity))
                self.events.append(Event(step, "adaptation_scheduled", i, c.adaptation_intensity, f"due={due}"))

    def _apply_adaptation(self, step: int) -> float:
        before = sum(self.health)
        carry = deque()
        while self.pending:
            due, node, amount = self.pending.popleft()
            if due > step:
                carry.append((due, node, amount)); continue
            affordable = max(0.0, self.resource - self.c.adaptation_cost)
            if affordable <= 0: continue
            amount = min(amount, affordable)
            old = self.health[node]
            self.health[node] = min(1.0, old + amount)
            actual = self.health[node] - old
            if actual > 0:
                self.resource -= actual + self.c.adaptation_cost
                self.events.append(Event(step, "adaptation_applied", node, actual))
        self.pending = carry
        return max(0.0, sum(self.health) - before)

    def _observe(self, step: int, damage: float, adaptation: float) -> dict:
        functional = sum(h >= self.c.functional_threshold for h in self.health) / self.c.nodes
        mean_health = fmean(self.health)
        failed_fraction = 1.0 - functional
        row = {
            "step": step, "mean_health": mean_health,
            "functional_fraction": functional, "failed_fraction": failed_fraction,
            "damage": damage / self.c.nodes,
            "adaptation": adaptation / self.c.nodes,
            "resource": self.resource,
            "damage_concentration_gini": gini([1.0 - h for h in self.health]),
        }
        self.series.append(row)
        return row

    def run(self) -> SimulationResult:
        c = self.c
        for step in range(c.steps):
            damage = self._damage_phase(step)
            self._schedule_adaptation(step)
            adaptation = self._apply_adaptation(step)
            row = self._observe(step, damage, adaptation)
            if row["failed_fraction"] >= c.collapse_fraction:
                self.events.append(Event(step, "collapse_threshold", None, row["failed_fraction"]))

        d = [x["damage"] for x in self.series]
        a = [x["adaptation"] for x in self.series]
        mean_d = fmean(d); mean_a = fmean(a)
        ratio = mean_a / mean_d if mean_d > EPS else (float("inf") if mean_a > 0 else 0.0)
        collapsed_steps = [x["step"] for x in self.series if x["failed_fraction"] >= c.collapse_fraction]
        functionality = [x["functional_fraction"] for x in self.series]
        summary = {
            "lambda_damage": mean_d,
            "lambda_adapt": mean_a,
            "R_star": ratio,
            "damage_trend": linear_rate(d),
            "adaptation_trend": linear_rate(a),
            "final_mean_health": self.series[-1]["mean_health"],
            "final_functional_fraction": functionality[-1],
            "minimum_functional_fraction": min(functionality),
            "area_of_functional_loss": area_of_loss(functionality),
            "first_collapse_step": min(collapsed_steps) if collapsed_steps else None,
            "collapsed": bool(collapsed_steps),
            "recovery_time": recovery_time(functionality, 1.0, c.recovery_window),
            "resource_remaining": self.resource,
            "event_count": len(self.events),
            "edge_count": sum(map(len, self.graph)) // 2,
            "limiar_R_star_supported": (ratio > 1.0) == (not bool(collapsed_steps)),
        }
        return SimulationResult(c.to_dict(), summary, self.series,
                                [e.to_dict() for e in self.events])
