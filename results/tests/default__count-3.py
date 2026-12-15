import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fare import shipping_fee  # noqa: E402


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg の範囲
@pytest.mark.parametrize("weight", [0, -1, 30.01, 31])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_30_is_valid():
    assert shipping_fee(1000, 30) == 600 + 20 * 100


# S3: 5000 以上かつ離島でなければ 0
@pytest.mark.parametrize("subtotal", [5000, 10000])
def test_free_shipping_at_threshold(subtotal):
    assert shipping_fee(subtotal, 25) == 0


def test_free_shipping_for_member():
    assert shipping_fee(5000, 1, member=True) == 0


def test_just_below_threshold_not_free():
    assert shipping_fee(4999, 1) == 600


# S4: 基本料金
def test_base_fee():
    assert shipping_fee(1000, 5) == 600


# S5: 重量加算
def test_weight_10_no_surcharge():
    assert shipping_fee(1000, 10) == 600


@pytest.mark.parametrize(
    "weight, expected",
    [(10.1, 700), (11, 700), (11.5, 800), (12, 800), (20.3, 1700)],
)
def test_heavy_surcharge_rounds_up(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_not_free_above_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_and_heavy():
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


# S7: 会員割引
def test_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_discount_all_combined():
    # (600 + 300 + 800) * 0.9 = 1530
    assert shipping_fee(6000, 13, remote=True, member=True) == 1530


def test_member_discount_heavy():
    # 料金は常に 100 円単位なので 1 割引で端数は出ない: (600 + 500) * 0.9 = 990
    assert shipping_fee(1000, 15, member=True) == 990


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [((1000, 1), {}), ((5000, 1), {}), ((1000, 10.5), {"member": True}), ((6000, 1), {"remote": True})],
)
def test_return_type_is_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
