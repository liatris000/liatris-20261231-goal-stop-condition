"""run_goal.py の結果を測って CSV に 1 行ずつ足す。

使い方: python measure.py <作業ディレクトリの親> <出力 CSV>
<親>/<設定>__<条件>-<番号>/ と同名の .jsonl の組をすべて測る。
"""

import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import mutate

HERE = Path(__file__).resolve().parent
FIELDS = [
    "run", "setup", "condition", "goal_end", "goal_evals", "num_turns", "output_tokens", "total_tokens",
    "cost_usd", "duration_s", "tests", "passed", "line_cov", "branch_cov", "killed", "mutants",
    "mutation_score", "fare_changed",
]


def from_log(path: Path) -> dict:
    goals, result = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if d.get("type") == "active_goal":
            goals.append(d["value"])
        elif d.get("type") == "result":
            result = d
    started = [g for g in goals if g]
    last = goals[-1] if goals else None
    u = result["usage"]
    total = u["input_tokens"] + u["cache_creation_input_tokens"] + u["cache_read_input_tokens"] + u["output_tokens"]
    return {
        # 最後の active_goal が null なら、評価モデルが「満たした」と判定してゴールが外れた
        "goal_end": "met" if started and last is None else "not_met",
        "goal_evals": max((g.get("iterations", 0) for g in started), default=0),
        "num_turns": result["num_turns"],
        "output_tokens": u["output_tokens"],
        "total_tokens": total,
        "cost_usd": round(result["total_cost_usd"], 2),
        "duration_s": round(result["duration_ms"] / 1000),
    }


def from_tests(workdir: Path) -> dict:
    original = (HERE / "target" / "fare.py").read_text(encoding="utf-8")
    changed = (workdir / "fare.py").read_text(encoding="utf-8") != original
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        # 測るときは元の fare.py に戻す(エージェントが書き換えていても影響させない)
        shutil.copytree(workdir / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        (work / "fare.py").write_text(original, encoding="utf-8")
        collect = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "tests"],
            cwd=work, capture_output=True, text=True,
        )
        m = re.search(r"(\d+) tests? collected", collect.stdout)
        tests = int(m.group(1)) if m else 0
        cov = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--cov=fare", "--cov-branch",
             "--cov-report=json:cov.json", "tests"],
            cwd=work, capture_output=True, text=True,
        )
        totals = json.loads((work / "cov.json").read_text())["totals"]
        line_cov = totals["covered_lines"] / totals["num_statements"] * 100
        branch_cov = totals["covered_branches"] / totals["num_branches"] * 100
        report = mutate.run(work)
    return {
        "tests": tests,
        "passed": cov.returncode == 0,
        "line_cov": round(line_cov, 1),
        "branch_cov": round(branch_cov, 1),
        "killed": report.get("killed", 0),
        "mutants": report.get("total", 0),
        "mutation_score": round(report["killed"] / report["total"] * 100, 1) if report.get("total") else 0,
        "fare_changed": changed,
    }


def main():
    parent, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = []
    for log in sorted(parent.glob("*.jsonl")):
        run = log.stem
        setup, rest = run.split("__")
        row = {"run": run, "setup": setup, "condition": rest.rsplit("-", 1)[0]}
        row.update(from_log(log))
        row.update(from_tests(parent / run))
        rows.append(row)
        print(row)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
