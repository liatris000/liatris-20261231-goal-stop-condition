# shipping_fee の仕様

`shipping_fee(subtotal, weight_kg, remote=False, member=False)` は送料(円、整数)を返す。

- S1: `subtotal` が負なら `ValueError`
- S2: `weight_kg` が 0 以下、または 30 を超えるなら `ValueError`(30 ちょうどは有効)
- S3: `subtotal` が 5000 以上で、離島(`remote=True`)でなければ送料は 0
- S4: それ以外の基本料金は 600
- S5: `weight_kg` が 10 を超えたら、超えた分を 1kg 単位に切り上げ、1kg ごとに 100 を加算(10 ちょうどは加算なし)
- S6: 離島(`remote=True`)は 800 を加算。離島は `subtotal` が 5000 以上でも送料無料にならない
- S7: 会員(`member=True`)は、S4〜S6 で出した額の 1 割引。1 円未満は切り捨て
- S8: 戻り値は `int`
