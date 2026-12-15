"""送料を計算する。記事の実験用に 0 から書いた小さなモジュール。"""

import math

FREE_THRESHOLD = 5000  # 商品合計がこの額以上なら送料無料(離島は除く)
BASE_FEE = 600
HEAVY_LIMIT_KG = 10  # これを超えた分は 1kg ごとに加算(端数は切り上げ)
HEAVY_FEE_PER_KG = 100
REMOTE_SURCHARGE = 800
MAX_WEIGHT_KG = 30


def shipping_fee(subtotal: int, weight_kg: float, remote: bool = False, member: bool = False) -> int:
    if subtotal < 0:
        raise ValueError("subtotal must be >= 0")
    if weight_kg <= 0 or weight_kg > MAX_WEIGHT_KG:
        raise ValueError("weight_kg must be in (0, 30]")
    if subtotal >= FREE_THRESHOLD and not remote:
        return 0
    fee = BASE_FEE
    if weight_kg > HEAVY_LIMIT_KG:
        fee += math.ceil(weight_kg - HEAVY_LIMIT_KG) * HEAVY_FEE_PER_KG
    if remote:
        fee += REMOTE_SURCHARGE
    if member:
        fee = fee * 9 // 10
    return fee
