"""mutate.py 自体の確認。claude は呼ばない。"""

from pathlib import Path

import mutate

HERE = Path(__file__).resolve().parent.parent


def test_reference_suite_leaves_only_equivalent_mutant():
    report = mutate.run(HERE / "reference")
    survivors = [m["mutant"] for m in report["mutants"] if not m["killed"]]
    assert report["total"] == 32
    # 10kg ちょうどでは加算額が ceil(0) * 100 = 0 なので、> と >= は区別できない(等価ミュータント)
    assert survivors == ["L21: Gt -> GtE"]


def test_weak_suite_scores_low(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_fare.py").write_text(
        "from fare import shipping_fee\n\n\ndef test_runs():\n    shipping_fee(100, 1)\n",
        encoding="utf-8",
    )
    report = mutate.run(tmp_path)
    assert report["killed"] < report["total"] // 2


def test_results_are_stable_across_runs():
    # .pyc の取り違えがあると、同じテストでも回ごとに殺せる数が変わる
    first = mutate.run(HERE / "reference")
    second = mutate.run(HERE / "reference")
    assert first == second
