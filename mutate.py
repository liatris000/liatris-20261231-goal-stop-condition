"""fare.py にミュータントを 1 つずつ入れて、tests/ が落ちるか(殺せるか)を数える。

使い方: python mutate.py <対象ディレクトリ> [--json]
対象ディレクトリには tests/ が入っている前提。fare.py が無ければ target/fare.py を使う。
"""

import ast
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CMP_SWAP = {
    ast.Lt: [ast.LtE, ast.Gt],
    ast.LtE: [ast.Lt, ast.GtE],
    ast.Gt: [ast.GtE, ast.Lt],
    ast.GtE: [ast.Gt, ast.LtE],
    ast.Eq: [ast.NotEq],
    ast.NotEq: [ast.Eq],
}
BIN_SWAP = {
    ast.Add: [ast.Sub],
    ast.Sub: [ast.Add],
    ast.Mult: [ast.FloorDiv],
    ast.FloorDiv: [ast.Mult, ast.Div],
}
BOOL_SWAP = {ast.And: ast.Or, ast.Or: ast.And}


def _sites(tree):
    """ミュータントを作れる場所を (説明, 書き換え関数) で列挙する。"""
    sites = []
    for idx, node in enumerate(ast.walk(tree)):
        line = getattr(node, "lineno", 0)
        if isinstance(node, ast.Compare):
            for new in CMP_SWAP.get(type(node.ops[0]), []):
                sites.append((idx, f"L{line}: {type(node.ops[0]).__name__} -> {new.__name__}", ("cmp", new)))
        elif isinstance(node, ast.BinOp):
            for new in BIN_SWAP.get(type(node.op), []):
                sites.append((idx, f"L{line}: {type(node.op).__name__} -> {new.__name__}", ("bin", new)))
        elif isinstance(node, ast.AugAssign) and type(node.op) in BIN_SWAP:
            for new in BIN_SWAP[type(node.op)]:
                sites.append((idx, f"L{line}: {type(node.op).__name__}= -> {new.__name__}=", ("aug", new)))
        elif isinstance(node, ast.BoolOp):
            new = BOOL_SWAP[type(node.op)]
            sites.append((idx, f"L{line}: {type(node.op).__name__} -> {new.__name__}", ("bool", new)))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            sites.append((idx, f"L{line}: not を外す", ("not", None)))
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            sites.append((idx, f"L{line}: {node.value} -> {node.value + 1}", ("int", node.value + 1)))
        elif isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "ceil":
            sites.append((idx, f"L{line}: math.ceil -> math.floor", ("ceil", None)))
    return sites


def _apply(tree, target_idx, kind, new):
    tree = copy.deepcopy(tree)
    for idx, node in enumerate(ast.walk(tree)):
        if idx != target_idx:
            continue
        if kind == "cmp":
            node.ops[0] = new()
        elif kind in ("bin", "aug"):
            node.op = new()
        elif kind == "bool":
            node.op = new()
        elif kind == "int":
            node.value = new
        elif kind == "ceil":
            node.func.attr = "floor"
        elif kind == "not":
            return _replace_not(tree, node)
        return tree
    raise ValueError(target_idx)


def _replace_not(tree, target):
    class T(ast.NodeTransformer):
        def visit_UnaryOp(self, node):
            if node is target:
                return node.operand
            return self.generic_visit(node)

    return T().visit(tree)


def _run_tests(workdir: Path) -> bool:
    """テストが全部通れば True(=ミュータントは生き残った)。"""
    # .pyc を書かせない。同じ秒に同じバイト数の fare.py を書くと、前のミュータントの
    # キャッシュ(mtime と サイズで照合)がそのまま読まれ、結果が実行ごとに揺れる
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    shutil.rmtree(workdir / "__pycache__", ignore_errors=True)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "tests"],
        cwd=workdir,
        capture_output=True,
        timeout=60,
        env=env,
    )
    return proc.returncode == 0


HERE = Path(__file__).resolve().parent


def run(target: Path):
    fare = target / "fare.py"
    if not fare.exists():
        fare = HERE / "target" / "fare.py"
    src = fare.read_text(encoding="utf-8")
    tree = ast.parse(src)
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(target / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        (work / "fare.py").write_text(src, encoding="utf-8")
        if not _run_tests(work):
            return {"error": "元のコードでテストが落ちる", "mutants": []}
        for idx, desc, (kind, new) in _sites(tree):
            mutant = ast.unparse(ast.fix_missing_locations(_apply(tree, idx, kind, new)))
            (work / "fare.py").write_text(mutant, encoding="utf-8")
            try:
                survived = _run_tests(work)
            except subprocess.TimeoutExpired:
                survived = False
            results.append({"mutant": desc, "killed": not survived})
    killed = sum(r["killed"] for r in results)
    return {"total": len(results), "killed": killed, "mutants": results}


def main():
    target = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    report = run(target)
    if "--json" in sys.argv:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    if "error" in report:
        print(report["error"])
        sys.exit(1)
    for r in report["mutants"]:
        if not r["killed"]:
            print(f"生き残り: {r['mutant']}")
    score = report["killed"] / report["total"] * 100
    print(f"ミューテーションスコア: {report['killed']}/{report['total']} = {score:.1f}%")


if __name__ == "__main__":
    main()
