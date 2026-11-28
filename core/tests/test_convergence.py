"""The tests of the expectation `within_own_convergence`: two numerical entries agree at the finest level they both ran
to within the sum of each one's own movement into it, or within the check's least bound where that is larger.

    uv run --project core --with pytest pytest -q core/tests
"""

from __future__ import annotations

import pytest

from test_core import RESULTS_SCHEMA
from test_reference import check, with_two_entries
from wg1core import comparator, experiment

LEVELS = ["low", "medium", "high"]


def entry(kinks: dict[str, float]) -> dict:
    """One entry's files for the member m1, a kink at each level."""
    return {"m1": {lv: {"types": [{"kink": k, "rule": {"c": [0.45, 0.68]}}]} for lv, k in kinks.items()}}


def evaluate(c: dict, results: dict, kinds: dict | None = None, order: list[str] = LEVELS) -> dict:
    kinds = kinds or {name: "numerical" for name in results}
    return comparator.evaluate_check(c, results, ["m1"], order, kinds)


AGREE = check("toolkits_agree", "toolkits", "types[].kink", "within_own_convergence")

# Two entries that move together toward one value, apart only by rounding: each moves 1e-6 to medium and 1e-8 to high.
TOGETHER = {"a": entry({"low": 1.3 + 1.01e-6, "medium": 1.3 + 1.0e-8, "high": 1.3}),
            "b": entry({"low": 1.3 + 1.01e-6 + 2e-16, "medium": 1.3 + 1.0e-8 + 2e-16, "high": 1.3 + 2e-16})}


def test_agreement_to_rounding_passes_where_a_fall_with_the_level_cannot():
    got = evaluate(AGREE, TOGETHER)
    assert got["verdict"] == "pass"
    [v] = got["values"]
    assert v["toolkits"] == ["a", "b"] and v["between"] == ["medium", "high"]
    assert v["values"]["high"] < 1e-15
    assert v["own_movements"]["a"] == pytest.approx(1.0e-8, rel=1e-6)
    assert v["bound"] == pytest.approx(2.0e-8, rel=1e-6)
    # the same files fail the strict fall between toolkits: a difference of rounding does not fall
    falls = check("toolkits_fall", "toolkits", "types[].kink", "falls_with_level")
    assert evaluate(falls, TOGETHER)["verdict"] == "fail"


def test_a_difference_larger_than_both_movements_fails():
    apart = {"a": TOGETHER["a"], "b": entry({"low": 1.31 + 1.01e-6, "medium": 1.31 + 1.0e-8, "high": 1.31})}
    got = evaluate(AGREE, apart)
    assert got["verdict"] == "fail"
    assert got["values"][0]["values"]["high"] == pytest.approx(0.01)


def test_the_least_bound_covers_two_entries_that_no_longer_move():
    still = {"a": entry({"low": 1.3, "medium": 1.3, "high": 1.3}),
             "b": entry({"low": 1.3 + 2e-16, "medium": 1.3 + 2e-16, "high": 1.3 + 2e-16})}
    assert evaluate(AGREE, still)["verdict"] == "fail"  # neither moves, so the bound is zero
    floored = {**AGREE, "least_bound": 1.0e-12}
    got = evaluate(floored, still)
    assert got["verdict"] == "pass" and got["values"][0]["bound"] == 1.0e-12 and got["least_bound"] == 1.0e-12
    # where the movements exceed it, the least bound changes nothing
    assert evaluate(floored, TOGETHER)["values"][0]["bound"] == pytest.approx(2.0e-8, rel=1e-6)


def test_it_reads_the_finest_level_both_entries_ran_and_the_one_before():
    two = {"a": TOGETHER["a"], "b": entry({lv: TOGETHER["b"]["m1"][lv]["types"][0]["kink"] for lv in ("low", "medium")})}
    got = evaluate(AGREE, two)
    assert got["verdict"] == "pass" and got["values"][0]["between"] == ["low", "medium"]
    # the check's own levels choose
    assert evaluate({**AGREE, "levels": ["low", "medium"]}, TOGETHER)["values"][0]["between"] == ["low", "medium"]


def test_with_one_level_or_an_exact_entry_it_does_not_apply():
    one = {name: entry({"high": files["m1"]["high"]["types"][0]["kink"]}) for name, files in TOGETHER.items()}
    assert evaluate(AGREE, one)["verdict"] == "not applicable"
    # an exact entry has no ladder of its own, so it is left out of the pair
    assert evaluate(AGREE, TOGETHER, {"a": "numerical", "b": "exact"})["verdict"] == "not applicable"


def test_the_report_shows_the_bound_and_the_movements():
    got = evaluate({**AGREE, "least_bound": 1.0e-12}, TOGETHER)
    text = comparator.as_markdown({"experiment": "tiny", "run": "r", "checks": [got], "reference": []})
    assert "within_own_convergence, least bound 1e-12" in text
    assert "within their own convergence 2e-08 (moved from medium to high: a 1e-08, b 1e-08)" in text


def test_the_experiment_checker_holds_its_rules(tmp_path):
    model = with_two_entries(tmp_path)
    exp, folder = experiment.load(model["experiment"]), model["experiment"].parent

    def problems(c: dict) -> str:
        return "\n".join(experiment.problems({**exp, "checks": [c]}, folder, RESULTS_SCHEMA))

    assert problems(AGREE) == ""
    assert problems({**AGREE, "least_bound": 1.0e-12}) == ""
    assert problems({**AGREE, "compare": "levels"}) != ""                                      # only between toolkits
    assert problems({**AGREE, "least_bound": 0.0}) != ""                                       # a positive bound
    assert problems(check("c", "toolkits", "types[].kink", "falls_with_level", least_bound=1.0e-12)) != ""
    assert "reads two levels" in problems({**AGREE, "levels": ["high"]})
