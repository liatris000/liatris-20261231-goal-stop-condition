# /goal の完了条件を、件数とミュータントで比べる

Claude Code の `/goal` に渡す完了条件を「テスト件数」「行カバレッジ」「仕様項目との対応」「ミューテーションスコア」の 4 通りに書き分け、同じ小さなモジュール(`target/fare.py`、送料の計算)のテストを書かせた。止まるまでのコスト(ターン数・トークン・時間)と、止まった時点のテストの検出力(自作のミューテーションで殺せた数)を比べるためのスクリプトと、実測結果を置いている。

| ファイル | 中身 |
|---|---|
| `target/fare.py` / `target/SPEC.md` | テストを書かせる対象と、その仕様(S1〜S8) |
| `mutate.py` | AST で比較・算術・定数・`and`/`or`・`not`・`math.ceil` を 1 か所ずつ入れ替え、テストが落ちるかを数える |
| `run_goal.py` | 完了条件ごとに `claude -p "/goal ..."` を走らせ、stream-json のログを残す |
| `measure.py` | ログとテストから、ターン数・トークン・カバレッジ・殺せたミュータント数を CSV にする |
| `summarize.py` | CSV を設定 × 完了条件の表にする |
| `reference/tests/` | 検出力の上限を知るために手で書いた参照テスト |
| `results/runs.csv` / `results/summary.md` | 33 回分の実測結果 |
| `results/tests/` | 各回でエージェントが書いたテスト |

## 前提

- Python 3.13.18(3.11 以上なら動く想定)
- pytest 9.1.1、pytest-cov 7.1.0、coverage 7.18.0(`requirements.txt`)
- `/goal` を実際に走らせる場合だけ: Claude Code 2.1.347 の `claude` コマンドにログイン済みであること。トークンを消費する

## 動かし方

```bash
git clone https://github.com/liatris000/liatris-20261231-goal-stop-condition.git
cd liatris-20261231-goal-stop-condition
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# mutate.py 自体のテスト(claude は呼ばない)
python -m pytest -q tests

# 参照テストの検出力を測る
python mutate.py reference

# 記録済みの結果を表にする
python summarize.py results/runs.csv
```

`/goal` を自分で走らせる場合(条件 1 つにつき 1 回、20〜70 秒ほど):

```bash
mkdir -p work
python run_goal.py count 1 work                  # 既定のモデル、SPEC.md あり
python run_goal.py coverage 1 work --model haiku --no-spec
python measure.py work work/runs.csv
python summarize.py work/runs.csv
```

条件名は `count` / `coverage` / `spec` / `mutation`。`mutate.py` は `mutation` のときだけ作業ディレクトリに渡す。

## 期待される出力

`python -m pytest -q tests`:

```
...                                                                      [100%]
3 passed in 31.71s
```

`python mutate.py reference`:

```
生き残り: L21: Gt -> GtE
ミューテーションスコア: 31/32 = 96.9%
```

生き残った 1 件は等価ミュータント(10kg ちょうどでは加算額が `math.ceil(0) * 100 = 0` になり、`>` と `>=` を区別できない)。このモジュールでは 31/32 が上限。

`python summarize.py results/runs.csv`(2026-12-15 に測った 33 回分):

| 設定 | 完了条件 | 回数 | 満たした判定 | ターン数(中央値) | 出力トークン(中央値) | 所要秒(中央値) | テスト件数 | 行/分岐カバレッジ | 殺したミュータント(各回) |
|---|---|---|---|---|---|---|---|---|---|
| default | count | 3 | 3/3 | 5 | 2305 | 22 | 26〜28 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| default | coverage | 3 | 3/3 | 5 | 2464 | 23 | 26〜30 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| default | spec | 3 | 3/3 | 3 | 2029 | 19 | 24〜41 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| default | mutation | 3 | 3/3 | 4 | 3316 | 38 | 23〜29 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| haiku | count | 3 | 3/3 | 5 | 4264 | 22 | 20〜27 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| haiku | coverage | 3 | 3/3 | 8 | 5815 | 30 | 34〜42 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| haiku | spec | 3 | 3/3 | 8 | 6668 | 33 | 25〜33 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| haiku | mutation | 3 | 3/3 | 7 | 11344 | 64 | 34〜53 | 100.0/100.0 | 31/32, 31/32, 31/32 |
| haiku-nospec | count | 3 | 3/3 | 4 | 3238 | 18 | 17〜21 | 100.0/100.0 | 30/32, 30/32, 28/32 |
| haiku-nospec | coverage | 3 | 3/3 | 7 | 4441 | 24 | 31〜37 | 100.0/100.0 | 30/32, 26/32, 31/32 |
| haiku-nospec | mutation | 3 | 3/3 | 7 | 10121 | 62 | 27〜32 | 100.0/100.0 | 31/32, 31/32, 31/32 |

`default` は `--model` を付けない既定のモデル(この実行では claude-opus-5-5)、`haiku` は `--model haiku`(claude-haiku-5-5)、`-nospec` は SPEC.md を渡さず `fare.py` だけを読ませた設定。

## 確かめていない範囲

- 対象は 27 行のモジュール 1 つだけ。大きなコードベースや、仕様があいまいな対象では測っていない
- 各設定・各条件 3 回ずつ。ばらつきの幅を言える回数ではない
- 33 回すべて、評価モデルは最初の判定で「満たした」と返した(`active_goal` の `iterations` が 0 のまま外れた)。完了条件に付けた「20 ターンで止める」の上限に達した回は無く、上限の効き方は確かめていない
- `haiku-nospec` に仕様ありの spec 条件は無い(仕様が無いと条件が書けないため)
- ミューテーションの種類は `mutate.py` の 7 種類だけ。mutmut などの既製ツールとは結果を突き合わせていない
- コスト(USD)は `claude -p` が返す `total_cost_usd` を CSV に残しているが、料金表とは照合していない

## 記事

https://zenn.dev/liatris/articles/20261231-goal-stop-condition
