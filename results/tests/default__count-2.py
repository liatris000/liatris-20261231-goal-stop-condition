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


# S2: weight_kg の範囲チェック
@pytest.mark.parametrize("weight", [0, -1, 30.01, 31])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_30_is_valid():
    # 600 + (30-10)*100 = 2600
    assert shipping_fee(1000, 30) == 2600


# S3: 5000 以上で離島でなければ無料
@pytest.mark.parametrize("subtotal", [5000, 10000])
def test_free_shipping_at_or_above_threshold(subtotal):
    assert shipping_fee(subtotal, 25) == 0


def test_free_shipping_ignores_member():
    assert shipping_fee(5000, 1, member=True) == 0


# S4: 基本料金
def test_base_fee_just_below_threshold():
    assert shipping_fee(4999, 1) == 600


# S5: 重量加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),
        (10.1, 700),
        (11, 700),
        (11.5, 800),
        (12, 800),
    ],
)
def test_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島加算
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_not_free_above_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_with_heavy():
    # 600 + 200 + 800
    assert shipping_fee(1000, 12, remote=True) == 1600


# S7: 会員割引(切り捨て)
def test_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_discount_with_remote_and_heavy():
    # (600 + 100 + 800) * 0.9 = 1350
    assert shipping_fee(1000, 11, remote=True, member=True) == 1350


def test_member_remote_above_threshold():
    # 離島は無料にならず割引のみ: 1400 * 0.9 = 1260
    assert shipping_fee(6000, 1, remote=True, member=True) == 1260


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 1), {}),
        ((1000, 10.5), {"member": True}),
        ((5000, 1), {}),
        ((5000, 15.3), {"remote": True, "member": True}),
    ],
)
def test_returns_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert type(result) is int
