"""shipping_fee のテスト。SPEC.md の S1〜S8 に対応する。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError, match="subtotal"):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError
@pytest.mark.parametrize("weight", [0, -0.5, 30.001, 31, 100])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError, match="weight_kg"):
        shipping_fee(1000, weight)


@pytest.mark.parametrize("weight", [0.001, 30])
def test_weight_boundaries_are_valid(weight):
    assert isinstance(shipping_fee(1000, weight), int)


# S3: subtotal >= 5000 かつ非離島なら送料 0
def test_free_shipping_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_free_shipping_above_threshold():
    assert shipping_fee(12345, 3) == 0


def test_no_free_shipping_just_below_threshold():
    assert shipping_fee(4999, 1) == 600


# S4: それ以外の基本料金は 600
def test_base_fee():
    assert shipping_fee(1000, 1) == 600


# S5: weight_kg > 10 の超過分を 1kg 単位に切り上げ、1kg ごとに 100 加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),     # ちょうど 10kg は加算なし
        (9.5, 600),
        (10.001, 700),  # 超過 0.001kg → 1kg に切り上げ
        (10.5, 700),
        (11, 700),      # 超過 1kg
        (11.01, 800),   # 超過 1.01kg → 2kg に切り上げ
        (15, 1100),
        (20, 1600),
        (30, 2600),     # 超過 20kg
    ],
)
def test_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: remote=True は 800 加算。離島は 5000 以上でも送料無料にならない
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 600 + 800


def test_remote_does_not_get_free_shipping():
    assert shipping_fee(5000, 1, remote=True) == 1400
    assert shipping_fee(99999, 1, remote=True) == 1400


def test_remote_with_heavy_surcharge():
    # 基本 600 + 重量超過 2kg 分 200 + 離島 800
    assert shipping_fee(1000, 12, remote=True) == 1600


# S7: member=True は S4〜S6 の額の 1 割引、1 円未満切り捨て
def test_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_discount_with_remote():
    # (600 + 800) の 1 割引 = 1260
    assert shipping_fee(1000, 1, remote=True, member=True) == 1260


def test_member_discount_with_heavy_surcharge():
    # (600 + 500) の 1 割引 = 990
    assert shipping_fee(1000, 15, member=True) == 990


def test_member_free_shipping_stays_free():
    assert shipping_fee(5000, 1, member=True) == 0


def test_member_discount_on_heavy_fee():
    # 基本 600 + 超過 1kg 100 = 700 → 1 割引 630。
    # 注: 各料金要素は 100 の倍数のため、現仕様では端数切り捨てが実際に発生する入力は無い。
    assert shipping_fee(1000, 11, member=True) == 630


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 1), {}),
        ((1000, 15), {"remote": True}),
        ((1000, 15), {"member": True}),
        ((5000, 1), {}),
    ],
)
def test_return_type_is_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
