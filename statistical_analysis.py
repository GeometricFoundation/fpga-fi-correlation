"""Statistics for comparing fault injection with beam tests (standard library only)."""
import math
from statistics import NormalDist


def wilson(k, n, confidence=0.95):
    """Wilson score interval for a proportion."""
    z = NormalDist().inv_cdf(0.5 + confidence / 2)
    p, d = k / n, 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z / d * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, mid - half), min(1.0, mid + half)


def difference_interval(k1, n1, k2, n2, confidence=0.95):
    """Newcombe interval for p1 - p2 (usable with zero counts)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1, confidence)
    l2, u2 = wilson(k2, n2, confidence)
    return (p1 - p2 - math.hypot(p1 - l1, u2 - p2),
            p1 - p2 + math.hypot(u1 - p1, p2 - l2))


def _poisson_cdf(k, mean):
    if mean == 0:
        return 1.0
    return math.fsum(math.exp(i * math.log(mean) - mean - math.lgamma(i + 1)) for i in range(k + 1))


def poisson_interval(k, confidence=0.95):
    """Exact (Garwood) interval for a Poisson mean."""
    tail = (1 - confidence) / 2

    def solve(count, target):  # the cdf decreases with the mean
        lo, hi = 0.0, count + 10 * math.sqrt(count + 1) + 20
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _poisson_cdf(count, mid) > target else (lo, mid)
        return (lo + hi) / 2

    return (0.0 if k == 0 else solve(k - 1, 1 - tail)), solve(k, tail)


def cross_section(events, fluence, confidence=0.95):
    """Events per unit fluence (cm^2), with counting uncertainty only."""
    lo, hi = poisson_interval(events, confidence)
    return events / fluence, lo / fluence, hi / fluence
