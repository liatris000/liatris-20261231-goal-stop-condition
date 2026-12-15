"""SPEC.md の S1〜S8 に沿った shipping_fee のテスト。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg が 0 以下、または 30 超なら ValueError(30 ちょうどは有効)
@pytest.mark.parametrize("weight", [0, -0.5, 30.01, 31])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_exactly_30_is_valid():
    # 600 + ceil(20) * 100
    assert shipping_fee(1000, 30) == 2600


# S3: subtotal 5000 以上かつ離島でなければ 0
@pytest.mark.parametrize("subtotal", [5000, 5001, 100000])
def test_free_shipping_at_or_above_threshold(subtotal):
    assert shipping_fee(subtotal, 1) == 0


def test_free_shipping_ignores_weight_and_member():
    assert shipping_fee(5000, 30, member=True) == 0


# S4: 基本料金 600
def test_base_fee_just_below_threshold():
    assert shipping_fee(4999, 1) == 600


# S5: 10kg 超過分を 1kg 単位に切り上げて 100 円ずつ加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),  # 10 ちょうどは加算なし
        (10.1, 700),  # 0.1kg 超過 → 1kg 分
        (11, 700),
        (11.5, 800),
        (20, 1600),
    ],
)
def test_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島は 800 加算、5000 以上でも無料にならない
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_not_free_above_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_with_heavy():
    # 600 + 300 + 800
    assert shipping_fee(1000, 12.5, remote=True) == 1700


# S7: 会員は 1 割引、1 円未満切り捨て
def test_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_discount_remote_heavy():
    # (600 + 300 + 800) * 0.9 = 1530
    assert shipping_fee(5000, 12.5, remote=True, member=True) == 1530


def test_member_discount_heavy():
    # (600 + 100) * 0.9 = 630
    assert shipping_fee(1000, 10.5, member=True) == 630


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 10.5), {}),
        ((1000, 1), {"member": True}),
        ((5000, 1), {}),
        ((5000, 25.3), {"remote": True, "member": True}),
    ],
)
def test_return_type_is_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
