from typing import List, Callable, Optional
import math

# Model constants
INITIAL_REFERRERS = 100
LIFETIME_CAPACITY = 10  # each referrer can refer up to 10 times (one per success)
DAILY_MAX_PER_REFERRER = 1.0  # at most one successful refer per day per referrer (modeled probabilistically)


def simulate(p: float, days: int) -> List[float]:
    """
    Returns list `cumulative_by_day` of length `days`,
    where element i is cumulative expected referrals at end of day (0-indexed).
    Deterministic expected-value compartment model:
      - Ci = expected count of referrers with i remaining referrals (i=0..LIFETIME_CAPACITY)
      - initially C[LIFETIME_CAPACITY]=INITIAL_REFERRERS
    On each day:
      expected_new = p * sum_{i=1..LIFETIME_CAPACITY} Ci
      for i=1..LIFETIME_CAPACITY:
         fraction p of Ci succeeds and moves to Ci-1
      newly referred become C[LIFETIME_CAPACITY]
    """
    if p <= 0:
        return [0.0]*days
    # Ci: index = remaining referrals
    C = [0.0] * (LIFETIME_CAPACITY + 1)
    C[LIFETIME_CAPACITY] = float(INITIAL_REFERRERS)
    cumulative = 0.0
    out = []
    for _ in range(days):
        active = sum(C[1:])  # those who can still refer
        expected_new = p * active
        cumulative += expected_new
        # update compartments
        newC = [0.0] * (LIFETIME_CAPACITY + 1)
        # those who fail to refer stay in same bin, successers move down one
        # for i in 1..LIFETIME_CAPACITY:
        for i in range(1, LIFETIME_CAPACITY + 1):
            stay = (1.0 - p) * C[i]
            down = p * C[i]
            newC[i] += stay  # remain with same remaining capacity
            newC[i-1] += down  # moved to i-1
        # C0 accumulates those who already had 0 plus any moved to 0
        newC[LIFETIME_CAPACITY] += expected_new  # new referrals become full-capacity referrers
        # Note: newC[0] already included from loop for i=1 -> newC[0] += p*C[1]
        C = newC
        out.append(cumulative)
    return out


def days_to_target(p: float, target_total: int, max_days_cap: int = 10**6) -> Optional[int]:
    """
    Efficiently find minimal days s.t. cumulative expected referrals >= target_total.
    Uses exponential search to find upper bound then binary search.
    Returns minimal day count (1-based index: returns day number where condition met),
    or None if unreachable before max_days_cap (or if p==0).
    """
    if p <= 0:
        return None
    # exponential search
    lo = 1
    hi = 1
    # quickly check day 1
    cum = simulate(p, 1)[-1]
    if cum >= target_total:
        return 1
    # grow hi
    while hi < max_days_cap:
        hi *= 2
        cum = simulate(p, hi)[-1]
        if cum >= target_total:
            break
    if hi >= max_days_cap and cum < target_total:
        return None
    # binary search between lo and hi
    lo = hi // 2
    best = None
    while lo <= hi:
        mid = (lo + hi) // 2
        cum_mid = simulate(p, mid)[-1]
        if cum_mid >= target_total:
            best = mid
            hi = mid - 1
        else:
            lo = mid + 1
    return best


def min_bonus_for_target(days: int, target_hires: int, adoption_prob: Callable[[float], float],
                         eps: float = 1e-3, max_bonus_limit: int = 10**6) -> Optional[int]:
    """
    Find minimal milestone bonus (rounded up to nearest $10) required to reach target_hires in given days.
    - adoption_prob(bonus) is monotonic non-decreasing function returning p in [0,1].
    - eps: tolerance for comparing expected hires (we consider >= target_hires - eps success)
    - max_bonus_limit: safety cap on search (in dollars)
    Returns bonus in dollars (multiple of 10), or None if unachievable.
    """
    # handle trivial
    if target_hires <= 0:
        return 0

    # Binary search on bonus in steps of $10. We'll search integer multiples: x = bonus/10
    def achievable_for_multiple(x_multiplier: int) -> bool:
        bonus = x_multiplier * 10
        p = adoption_prob(bonus)
        if p <= 0:
            return False
        cum = simulate(p, days)[-1]
        return cum + 1e-12 >= (target_hires - eps)

    # Exponential raise upper bound
    lo = 0
    hi_multiplier = 1
    # clamp to max multiplier
    max_multiplier = max_bonus_limit // 10
    if max_multiplier <= 0:
        return None

    if achievable_for_multiple(0):
        return 0

    while hi_multiplier <= max_multiplier and not achievable_for_multiple(hi_multiplier):
        hi_multiplier *= 2

    if hi_multiplier > max_multiplier:
        # try final check at max_multiplier
        if not achievable_for_multiple(max_multiplier):
            return None
        hi_multiplier = max_multiplier

    lo_multiplier = hi_multiplier // 2
    # binary search multiplication factor
    best = None
    while lo_multiplier <= hi_multiplier:
        mid = (lo_multiplier + hi_multiplier) // 2
        if achievable_for_multiple(mid):
            best = mid
            hi_multiplier = mid - 1
        else:
            lo_multiplier = mid + 1
    if best is None:
        return None
    return best * 10
