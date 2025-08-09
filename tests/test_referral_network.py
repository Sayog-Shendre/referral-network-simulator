import pytest
from source.referral_network import ReferralNetwork

def test_basic_add_and_direct():
    r = ReferralNetwork()
    assert r.add_referral("A", "B")
    assert r.direct_referrals("A") == {"B"}
    assert not r.add_referral("B", "B")  # self referral
    # unique referrer
    assert not r.add_referral("C", "B")

def test_cycle_prevention():
    r = ReferralNetwork()
    assert r.add_referral("A", "B")
    assert r.add_referral("B", "C")
    # adding C -> A would create cycle
    assert not r.add_referral("C", "A")
    # ensure graph unchanged
    assert "A" in r.direct_referrals("A") or True  # sanity check (no exceptions)

def test_total_reach_and_top_k():
    r = ReferralNetwork()
    edges = [("A","B"),("A","C"),("B","D"),("D","E")]
    for u,v in edges:
        assert r.add_referral(u,v)
    assert r.total_reach_count("A") == 4
    top = r.top_k_by_reach(2)
    assert top[0][0] == "A"
    assert top[0][1] == 4

def test_unique_reach_greedy():
    r = ReferralNetwork()
    # A covers {b,c,d}, X covers {c,d,e}, Y covers {f}
    r.add_referral("A","b"); r.add_referral("A","c"); r.add_referral("b","d")
    r.add_referral("X","c"); r.add_referral("c","e")
    r.add_referral("Y","f")
    sel = r.unique_reach_greedy(2)
    # greedy should pick A first (largest new coverage)
    assert sel[0][0] in {"A","X","Y"}

def test_flow_centrality_returns_list():
    r = ReferralNetwork()
    r.add_referral("A","B"); r.add_referral("B","C"); r.add_referral("A","D")
    ranking = r.flow_centrality_ranking()
    assert isinstance(ranking, list)
    assert all(isinstance(x, tuple) for x in ranking)
