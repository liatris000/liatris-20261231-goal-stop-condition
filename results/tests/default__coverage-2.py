"""SPEC.md の S1〜S8 に沿った shipping_fee のテスト。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
@pytest.mark.parametrize("subtotal", [-1, -5000])
def test_negative_subtotal_raises(subtotal):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, 1)


def test_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg が 0 以下、または 30 超なら ValueError(30 ちょうどは有効)
@pytest.mark.parametrize("weight", [0, -1, -0.1, 30.01, 31])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


@pytest.mark.parametrize("weight", [0.01, 30])
def test_weight_boundaries_are_valid(weight):
    shipping_fee(1000, weight)


# S3: 5000 以上かつ離島でなければ 0
@pytest.mark.parametrize("subtotal", [5000, 10000])
def test_free_shipping_at_threshold(subtotal):
    assert shipping_fee(subtotal, 30) == 0
    assert shipping_fee(subtotal, 30, member=True) == 0


def test_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1) == 600


# S4: 基本料金 600
def test_base_fee():
    assert shipping_fee(1000, 5) == 600


# S5: 10kg 超過分を 1kg 単位で切り上げ、1kg ごとに 100 加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),
        (10.1, 700),
        (11, 700),
        (11.5, 800),
        (12, 800),
        (30, 2600),
    ],
)
def test_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島は 800 加算、5000 以上でも無料にならない
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_not_free_above_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_and_heavy():
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


# S7: 会員は 1 割引、1 円未満切り捨て
@pytest.mark.parametrize(
    "kwargs, expected",
    [
        (dict(subtotal=1000, weight_kg=1), 540),
        (dict(subtotal=1000, weight_kg=11), 630),
        (dict(subtotal=1000, weight_kg=1, remote=True), 1260),
        (dict(subtotal=5000, weight_kg=30, remote=True), 3060),
    ],
)
def test_member_discount(kwargs, expected):
    assert shipping_fee(member=True, **kwargs) == expected


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((5000, 1), {}),
        ((1000, 10.5), {}),
        ((1000, 10.5), dict(remote=True, member=True)),
    ],
)
def test_returns_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
