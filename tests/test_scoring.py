import pytest

from gtm_agent.scoring import get_tier, score_company, score_region, score_size


def test_bank_ranks_above_bakery():
    bank = score_company({"employee_count": 90000,
                          "industry_category": "banking", "country": "Germany"})
    bakery = score_company({"employee_count": 12,
                            "industry_category": "other", "country": "Germany"})
    assert (bank["score"], bank["tier"]) == (100, "A")
    assert (bakery["score"], bakery["tier"]) == (25, "C")


@pytest.mark.parametrize("employees, points", [
    (None, 0), (49, 0), (50, 15), (249, 15), (250, 25),
    (999, 25), (1000, 35), (4999, 35), (5000, 40),
])
def test_size_boundaries(employees, points):
    assert score_size(employees) == points


@pytest.mark.parametrize("score, tier", [(75, "A"), (74, "B"), (50, "B"), (49, "C")])
def test_tier_boundaries(score, tier):
    assert get_tier(score) == tier


def test_region():
    assert score_region("Germany") == 25
    assert score_region("Switzerland") == 10
    assert score_region(None) == 0