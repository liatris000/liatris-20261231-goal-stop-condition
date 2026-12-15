"""SPEC.md の S1〜S8 を検証する pytest テスト。fare.py は変更しない。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_S1_negative_subtotal_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


def test_S1_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError(30 ちょうどは有効)
def test_S2_zero_weight_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(1000, 0)


def test_S2_negative_weight_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(1000, -0.5)


def test_S2_weight_over_30_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(1000, 30.1)


def test_S2_weight_exactly_30_is_valid():
    assert shipping_fee(1000, 30) == 600 + 20 * 100


# S3: subtotal が 5000 以上で、離島でなければ送料は 0
def test_S3_subtotal_at_threshold_is_free_shipping():
    assert shipping_fee(5000, 1.0) == 0


def test_S3_subtotal_just_below_threshold_is_not_free():
    assert shipping_fee(4999, 1.0) == 600


def test_S3_remote_with_large_subtotal_is_not_free():
    assert shipping_fee(5000, 1.0, remote=True) == 600 + 800


# S4: それ以外の基本料金は 600
def test_S4_base_fee_is_600_for_light_mainland_order():
    assert shipping_fee(1000, 1.0) == 600


def test_S4_base_fee_applies_at_weight_10():
    assert shipping_fee(1000, 10) == 600


# S5: weight_kg が 10 を超えたら、超えた分を 1kg 単位に切り上げ、1kg ごとに 100 を加算
def test_S5_weight_exactly_10_has_no_extra_charge():
    assert shipping_fee(1000, 10.0) == 600


def test_S5_fraction_over_10_rounds_up_to_one_kg_step():
    # 10.5kg -> 超過 0.5kg -> 切り上げ 1kg -> +100
    assert shipping_fee(1000, 10.5) == 600 + 100


def test_S5_each_full_kg_over_10_adds_100():
    # 13kg -> 超過 3kg -> +300
    assert shipping_fee(1000, 13) == 600 + 300


def test_S5_just_over_integer_step_rounds_up():
    # 12.01kg -> 超過 2.01kg -> 切り上げ 3kg -> +300
    assert shipping_fee(1000, 12.01) == 600 + 300


# S6: 離島は 800 を加算
def test_S6_remote_adds_800_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_S6_remote_surcharge_stacks_with_heavy_fee():
    # 12kg -> +200、離島 +800
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


# S7: 会員は S4〜S6 で出した額の 1 割引。1 円未満は切り捨て
def test_S7_member_gets_10_percent_discount_on_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_S7_member_discount_on_heavy_fee_gives_exact_integer():
    # 10.5kg -> 600 + 100 = 700 -> 700 * 0.9 = 630
    assert shipping_fee(1000, 10.5, member=True) == 630


def test_S7_member_discount_applies_after_remote_surcharge():
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


def test_S7_member_free_shipping_stays_zero():
    assert shipping_fee(5000, 1.0, member=True) == 0


# S8: 戻り値は int
def test_S8_return_type_is_int_for_base_fee():
    assert type(shipping_fee(1000, 1.0)) is int


def test_S8_return_type_is_int_for_heavy_fractional_weight():
    assert type(shipping_fee(1000, 12.5)) is int


def test_S8_return_type_is_int_for_member_discount():
    assert type(shipping_fee(1000, 1.0, member=True)) is int


def test_S8_return_type_is_int_for_free_shipping():
    assert type(shipping_fee(5000, 1.0)) is int
