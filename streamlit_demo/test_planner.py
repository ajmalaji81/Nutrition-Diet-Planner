from planner import calculate


def test_maintain_male():
    r = calculate("Male", 30, 170, 70, "Moderate (3-5 days/week)", "Maintain")
    assert r["bmr"] == 1618
    assert r["calories"] == r["tdee"]


def test_lose_is_500_below():
    m = calculate("Female", 30, 165, 60, "Sedentary", "Maintain")
    l = calculate("Female", 30, 165, 60, "Sedentary", "Lose weight")
    assert m["calories"] - l["calories"] == 500
