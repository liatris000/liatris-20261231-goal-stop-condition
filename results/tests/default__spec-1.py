"""SPEC.md の S1〜S8 に対応する shipping_fee のテスト。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
@pytest.mark.parametrize("subtotal", [-1, -5000])
def test_s1_negative_subtotal_raises(subtotal):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, 1)


def test_s1_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg が 0 以下、または 30 超なら ValueError(30 ちょうどは有効)
@pytest.mark.parametrize("weight", [0, -0.5, -1, 30.01, 31])
def test_s2_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_s2_weight_30_is_valid():
    # 600 + (30-10)*100
    assert shipping_fee(1000, 30) == 2600


def test_s2_small_positive_weight_is_valid():
    assert shipping_fee(1000, 0.01) == 600


# S3: subtotal >= 5000 かつ離島でなければ 0
@pytest.mark.parametrize("subtotal", [5000, 10000])
def test_s3_free_shipping_at_or_above_threshold(subtotal):
    assert shipping_fee(subtotal, 1) == 0


def test_s3_free_shipping_ignores_weight_and_member():
    assert shipping_fee(5000, 30) == 0
    assert shipping_fee(5000, 25, member=True) == 0


def test_s3_just_below_threshold_is_not_free():
    assert shipping_fee(4999, 1) == 600


# S4: それ以外の基本料金は 600
@pytest.mark.parametrize("subtotal", [0, 1000, 4999])
def test_s4_base_fee(subtotal):
    assert shipping_fee(subtotal, 5) == 600


# S5: 10kg 超過分を 1kg 単位に切り上げて 100 ずつ加算(10 ちょうどは加算なし)
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),
        (10.0, 600),
        (10.1, 700),
        (10.5, 700),
        (11, 700),
        (11.01, 800),
        (12, 800),
        (15.5, 1200),
    ],
)
def test_s5_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島は 800 加算、5000 以上でも無料にならない
def test_s6_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


@pytest.mark.parametrize("subtotal", [5000, 20000])
def test_s6_remote_not_free_above_threshold(subtotal):
    assert shipping_fee(subtotal, 1, remote=True) == 1400


def test_s6_remote_with_heavy():
    # 600 + 200 + 800
    assert shipping_fee(1000, 12, remote=True) == 1600


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て
@pytest.mark.parametrize(
    "kwargs, expected",
    [
        (dict(subtotal=1000, weight_kg=1), 540),  # 600 * 0.9
        (dict(subtotal=1000, weight_kg=11), 630),  # 700 * 0.9
        (dict(subtotal=1000, weight_kg=1, remote=True), 1260),  # 1400 * 0.9
        (dict(subtotal=9000, weight_kg=12.5, remote=True), 1530),  # 1700 * 0.9
        (dict(subtotal=1000, weight_kg=30, remote=True), 3060),  # 3400 * 0.9
    ],
)
def test_s7_member_discount(kwargs, expected):
    assert shipping_fee(member=True, **kwargs) == expected


def test_s7_member_discount_is_floored_int():
    # すべての組み合わせで「非会員額 * 9 / 10 の切り捨て」と一致すること
    for subtotal in (0, 4999, 5000):
        for weight in (0.5, 10, 10.2, 13.7, 29.9, 30):
            for remote in (False, True):
                base = shipping_fee(subtotal, weight, remote=remote)
                assert shipping_fee(subtotal, weight, remote=remote, member=True) == base * 9 // 10


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 1), {}),
        ((5000, 1), {}),
        ((1000, 10.5), {}),
        ((1000, 12.3), {"remote": True}),
        ((1000, 12.3), {"remote": True, "member": True}),
        ((1000, 1.5), {"member": True}),
    ],
)
def test_s8_returns_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert type(result) is int
