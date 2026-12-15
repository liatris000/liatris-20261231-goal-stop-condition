"""shipping_fee の仕様 S1〜S8 を境界値込みで検証する。"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fare import shipping_fee  # noqa: E402


# S1: subtotal が負なら ValueError(0 は有効)
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_valid_and_pays_base_fee():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg は (0, 30]
@pytest.mark.parametrize("weight", [0, -0.5, -1])
def test_weight_at_or_below_zero_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_small_positive_weight_is_valid():
    assert shipping_fee(1000, 0.5) == 600


def test_weight_exactly_30_is_valid():
    assert shipping_fee(1000, 30) == 2600  # 600 + (30-10)*100


@pytest.mark.parametrize("weight", [30.5, 31])
def test_weight_over_30_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


# S3: subtotal >= 5000 かつ非離島なら 0
def test_free_shipping_exactly_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_just_below_threshold_pays_fee():
    assert shipping_fee(4999, 1) == 600


def test_free_shipping_above_threshold():
    assert shipping_fee(6000, 1) == 0


def test_free_shipping_does_not_apply_to_remote():
    assert shipping_fee(5000, 1, remote=True) == 1400  # 600 + 800


# S4: 基本料金 600
def test_base_fee_for_light_domestic_order():
    assert shipping_fee(1000, 1) == 600
    assert shipping_fee(4000, 9) == 600


# S5: 10kg を超えた分を 1kg 単位で切り上げ、1kg ごとに 100
@pytest.mark.parametrize(
    "weight, expected",
    [
        (5, 600),     # 下回る場合は加算しない
        (10, 600),    # ちょうど 10 は加算なし
        (10.5, 700),  # 0.5kg 超過は 1kg 扱い(切り上げ)
        (11, 700),
        (11.5, 800),  # 1.5kg 超過は 2kg 扱い
        (12, 800),
        (30, 2600),
    ],
)
def test_heavy_surcharge_rounds_up_per_kg(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島は 800 加算。離島は 5000 以上でも無料にならない
def test_remote_adds_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_with_heavy_weight_adds_both():
    assert shipping_fee(1000, 15, remote=True) == 600 + 500 + 800


def test_remote_over_threshold_is_not_free():
    assert shipping_fee(6000, 1, remote=True) == 1400


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て
def test_member_discount_on_base_fee():
    assert shipping_fee(1000, 1, member=True) == 540  # 600 * 9 // 10


def test_member_discount_applies_after_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True, member=True) == 1260  # 1400 * 9 // 10


def test_member_discount_applies_after_heavy_surcharge():
    assert shipping_fee(1000, 11.5, member=True) == 720  # 800 * 9 // 10


def test_member_free_shipping_stays_zero():
    assert shipping_fee(5000, 1, member=True) == 0


def test_member_remote_over_threshold():
    assert shipping_fee(6000, 1, remote=True, member=True) == 1260


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 1), {}),
        ((1000, 1), {"member": True}),
        ((1000, 1), {"remote": True, "member": True}),
        ((1000, 11.5), {"member": True}),
        ((6000, 1), {}),
    ],
)
def test_return_type_is_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert type(result) is int
