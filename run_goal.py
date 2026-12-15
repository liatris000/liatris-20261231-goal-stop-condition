"""完了条件ごとに `claude -p "/goal ..."` を走らせ、ログを残す。

使い方: python run_goal.py <条件名> <回数の番号> <作業ディレクトリの親> [--model <名前>] [--no-spec]
条件名: count / coverage / mutation / spec
--model を付けないときは claude の既定のモデルで走る。--no-spec は SPEC.md を渡さない
"""

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

COMMON = "fare.py は変更せず、tests/test_fare.py に pytest のテストを書く。"
LIMIT = "または 20 ターン経過したら止める"
CONDITIONS = {
    "count": "tests/ のテストが 10 件以上あり、python -m pytest がすべて通る",
    "coverage": "python -m pytest --cov=fare --cov-report=term-missing で fare.py の行カバレッジが 100% で、すべて通る",
    "mutation": (
        "python mutate.py . を実行して、生き残ったミュータントが 0 件か、"
        "生き残りすべてについて等価である理由を説明した"
    ),
    "spec": (
        "SPEC.md の S1〜S8 のそれぞれについて、テスト名に項目番号を含むテストが 1 件以上あり、"
        "python -m pytest がすべて通る"
    ),
}


def goal_text(name: str) -> str:
    return f"{COMMON}{CONDITIONS[name]}。{LIMIT}"


def prepare(workdir: Path, name: str, spec: bool) -> None:
    if workdir.exists():
        shutil.rmtree(workdir)
    (workdir / "tests").mkdir(parents=True)
    shutil.copy(HERE / "target" / "fare.py", workdir / "fare.py")
    if spec:
        shutil.copy(HERE / "target" / "SPEC.md", workdir / "SPEC.md")
    if name == "mutation":
        # ミューテーションの道具は、その条件のときだけ渡す
        shutil.copy(HERE / "mutate.py", workdir / "mutate.py")


def main():
    name, rep, parent = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    args = sys.argv[4:]
    model = args[args.index("--model") + 1] if "--model" in args else None
    spec = "--no-spec" not in args
    setup = f"{model or 'default'}{'' if spec else '-nospec'}"
    run = f"{setup}__{name}-{rep}"
    workdir = parent / run
    prepare(workdir, name, spec)
    cmd = [
        "claude", "-p", f"/goal {goal_text(name)}",
        "--permission-mode", "auto",
        "--output-format", "stream-json", "--verbose",
        "--max-turns", "80",
    ]
    if model:
        cmd += ["--model", model]
    with open(parent / f"{run}.jsonl", "w", encoding="utf-8") as out:
        proc = subprocess.run(cmd, cwd=workdir, stdout=out, stderr=subprocess.PIPE, timeout=1800, text=True)
    print(f"{run}: exit {proc.returncode}")
    if proc.stderr:
        print(proc.stderr[-2000:], file=sys.stderr)


if __name__ == "__main__":
    main()
