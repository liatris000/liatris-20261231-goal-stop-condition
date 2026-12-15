"""shipping_fee のテスト。仕様は SPEC.md の S1〜S8 に対応する。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_s1_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


def test_s1_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError
@pytest.mark.parametrize("weight", [0, -0.5, 30.1, 100])
def test_s2_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_s2_weight_exactly_30_is_valid():
    # 10kg超過分 20kg → 20 * 100 = 2000 加算、基本料金 600 → 2600
    assert shipping_fee(1000, 30) == 2600


def test_s2_small_positive_weight_is_valid():
    assert shipping_fee(1000, 0.1) == 600


# S3: subtotal >= 5000 かつ離島でなければ送料 0
def test_s3_free_shipping_at_threshold():
    assert shipping_fee(5000, 1.0) == 0


def test_s3_free_shipping_above_threshold():
    assert shipping_fee(12345, 3.0) == 0


def test_s3_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1.0) == 600


# S4: 基本料金は 600
def test_s4_base_fee():
    assert shipping_fee(1000, 2.0) == 600


# S5: 10kg 超えは超過分を 1kg 単位に切り上げ、1kg あたり 100 加算
def test_s5_exactly_10kg_has_no_heavy_surcharge():
    assert shipping_fee(1000, 10.0) == 600


def test_s5_fraction_over_10kg_rounds_up_to_one_kg():
    # 10.5kg → 超過 0.5kg → 切り上げ 1kg → +100
    assert shipping_fee(1000, 10.5) == 700


def test_s5_one_kg_over_is_one_step():
    assert shipping_fee(1000, 11.0) == 700


def test_s5_just_over_11kg_rounds_to_two_steps():
    assert shipping_fee(1000, 11.01) == 800


# S6: 離島は 800 加算。離島は 5000 以上でも送料無料にならない
def test_s6_remote_adds_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_s6_remote_not_free_even_above_threshold():
    assert shipping_fee(5000, 1.0, remote=True) == 600 + 800


def test_s6_remote_with_heavy_weight_adds_both():
    # 基本 600 + 超過 2kg (200) + 離島 800 = 1600
    assert shipping_fee(1000, 12.0, remote=True) == 1600


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て
def test_s7_member_discount_on_base_fee():
    # 600 * 0.9 = 540
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_s7_member_discount_on_heavy_surcharge():
    # 基本 600 + 超過 1kg 100 = 700 → 1 割引 630
    assert shipping_fee(1000, 10.5, member=True) == 630


def test_s7_member_discount_not_applied_when_free():
    # 送料無料は 0 のまま。会員でも 0
    assert shipping_fee(6000, 1.0, member=True) == 0


def test_s7_member_discount_with_remote_applies_to_total():
    # 基本 600 + 離島 800 = 1400 → 1260
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 1.0), {}),
        ((1000, 12.5), {"remote": True}),
        ((1000, 12.5), {"member": True}),
        ((6000, 1.0), {"member": True}),
    ],
)
def test_s8_return_type_is_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
