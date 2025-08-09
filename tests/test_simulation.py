from source.simulation import simulate, days_to_target, min_bonus_for_target

def test_simulate_zero_p():
    out = simulate(0.0, 5)
    assert out == [0.0]*5

def test_simulate_basic_growth():
    out = simulate(0.5, 3)
    # cumulative should be non-decreasing
    assert out[0] <= out[1] <= out[2]

def test_days_to_target_simple():
    p = 0.5
    days_needed = days_to_target(p, 1)
    assert days_needed is not None and days_needed >= 1

def test_min_bonus_for_target_trivial():
    # adoption_prob: zero until large bonus, simple linear mapping
    def adoption_prob(bonus):
        return min(1.0, bonus / 100.0)
    res = min_bonus_for_target(days=10, target_hires=50, adoption_prob=adoption_prob, eps=1e-3)
    # should return some multiple of 10
    assert res is None or (res % 10 == 0)
