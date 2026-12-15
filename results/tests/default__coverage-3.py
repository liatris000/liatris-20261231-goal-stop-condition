"""SPEC.md (S1〜S8) に基づく shipping_fee のテスト。"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fare import shipping_fee  # noqa: E402


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError(30 ちょうどは有効)
@pytest.mark.parametrize("weight", [0, -1, 30.01, 31])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_30_is_valid():
    # 600 + ceil(20) * 100
    assert shipping_fee(1000, 30) == 2600


def test_small_positive_weight_is_valid():
    assert shipping_fee(1000, 0.01) == 600


# S3: subtotal >= 5000 かつ離島でなければ 0
@pytest.mark.parametrize("subtotal", [5000, 10000])
def test_free_shipping_at_or_above_threshold(subtotal):
    assert shipping_fee(subtotal, 1) == 0


def test_free_shipping_ignores_weight_and_member():
    assert shipping_fee(5000, 30, member=True) == 0


def test_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1) == 600


# S4: 基本料金 600
def test_base_fee():
    assert shipping_fee(1000, 5) == 600


# S5: 10kg 超過分を 1kg 単位で切り上げ、1kg ごとに 100 加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),  # 10 ちょうどは加算なし
        (10.1, 700),  # 0.1kg 超過 -> 1kg に切り上げ
        (11, 700),
        (11.5, 800),
        (12, 800),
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
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


# S7: 会員は 1 割引、1 円未満切り捨て
def test_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_discount_with_heavy_and_remote():
    # (600 + 300 + 800) * 0.9 = 1530
    assert shipping_fee(5000, 12.5, remote=True, member=True) == 1530


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((5000, 1), {}),
        ((1000, 10.5), {}),
        ((1000, 1), {"remote": True, "member": True}),
    ],
)
def test_return_type_is_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert type(result) is int
