"""SPEC.md (S1〜S8) に沿った shipping_fee のテスト。"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fare import shipping_fee  # noqa: E402


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg の範囲は (0, 30]
@pytest.mark.parametrize("weight", [0, -0.5, 30.01, 31])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_30_is_valid():
    # 20kg 超過 → 600 + 2000
    assert shipping_fee(1000, 30) == 2600


# S3: 5000 以上かつ離島でなければ 0
@pytest.mark.parametrize("subtotal", [5000, 10000])
def test_free_shipping_at_threshold(subtotal):
    assert shipping_fee(subtotal, 25, member=True) == 0


def test_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1) == 600


# S4: 基本料金 600
def test_base_fee():
    assert shipping_fee(1000, 5) == 600


# S5: 10kg 超過分は 1kg 単位切り上げで 100 円ずつ加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),
        (10.1, 700),
        (11, 700),
        (11.5, 800),
        (15, 1100),
    ],
)
def test_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島は 800 加算、5000 以上でも無料にならない
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_not_free_over_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_and_heavy():
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


# S7: 会員は 1 割引、1 円未満切り捨て
def test_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_discount_all_surcharges():
    # (600 + 100 + 800) * 0.9 = 1350
    assert shipping_fee(1000, 10.5, remote=True, member=True) == 1350


def test_member_discount_heavy():
    # 料金は常に 100 円単位なので、現仕様では切り捨てが効く端数は発生しない
    assert shipping_fee(1000, 25, member=True) == 1890
    assert shipping_fee(1000, 11, member=True) == 630


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 10.5), {}),
        ((1000, 10.5), {"member": True}),
        ((6000, 1), {}),
        ((6000, 1), {"remote": True, "member": True}),
    ],
)
def test_returns_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
