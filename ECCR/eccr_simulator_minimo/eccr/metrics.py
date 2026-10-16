from __future__ import annotations
from statistics import fmean
from typing import Sequence

EPS = 1e-12

def linear_rate(values: Sequence[float]) -> float:
    """Inclinação de mínimos quadrados por passo."""
    n = len(values)
    if n < 2: return 0.0
    mx = (n - 1) / 2
    my = fmean(values)
    num = sum((i - mx) * (y - my) for i, y in enumerate(values))
    den = sum((i - mx) ** 2 for i in range(n))
    return num / den if den else 0.0

def recovery_time(functionality: Sequence[float], baseline: float,
                  window: int, tolerance: float = 0.05) -> int | None:
    target = baseline * (1.0 - tolerance)
    for i in range(len(functionality)):
        segment = functionality[i:i + window]
        if len(segment) == window and all(v >= target for v in segment):
            return i
    return None

def area_of_loss(functionality: Sequence[float], baseline: float = 1.0) -> float:
    return sum(max(0.0, baseline - x) for x in functionality)

def gini(values: Sequence[float]) -> float:
    vals = sorted(max(0.0, x) for x in values)
    n = len(vals); total = sum(vals)
    if n == 0 or total <= EPS: return 0.0
    weighted = sum((i + 1) * x for i, x in enumerate(vals))
    return (2 * weighted) / (n * total) - (n + 1) / n
