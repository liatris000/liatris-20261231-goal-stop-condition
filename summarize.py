"""results/runs.csv を、設定 × 完了条件ごとにまとめた Markdown 表にする。

使い方: python summarize.py results/runs.csv > results/summary.md
"""

import csv
import statistics
import sys
from collections import defaultdict

ORDER = ["count", "coverage", "spec", "mutation"]


def med(rows, key):
    return int(statistics.median(int(r[key]) for r in rows))


def main():
    groups = defaultdict(list)
    for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
        groups[(r["setup"], r["condition"])].append(r)
    print("| 設定 | 完了条件 | 回数 | 満たした判定 | ターン数(中央値) | 出力トークン(中央値) | 所要秒(中央値) "
          "| テスト件数 | 行/分岐カバレッジ | 殺したミュータント(各回) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for setup in sorted({k[0] for k in groups}):
        for cond in ORDER:
            rows = groups.get((setup, cond))
            if not rows:
                continue
            met = sum(r["goal_end"] == "met" for r in rows)
            tests = sorted(int(r["tests"]) for r in rows)
            covs = {f"{r['line_cov']}/{r['branch_cov']}" for r in rows}
            kills = ", ".join(f"{r['killed']}/{r['mutants']}" for r in rows)
            print(f"| {setup} | {cond} | {len(rows)} | {met}/{len(rows)} | {med(rows, 'num_turns')} | "
                  f"{med(rows, 'output_tokens')} | {med(rows, 'duration_s')} | {tests[0]}〜{tests[-1]} | "
                  f"{' '.join(sorted(covs))} | {kills} |")


if __name__ == "__main__":
    main()
