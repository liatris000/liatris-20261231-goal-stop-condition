"""shipping_fee の仕様(SPEC.md の S1〜S8)を確認するテスト。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_s1_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


def test_s1_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError
@pytest.mark.parametrize("weight", [0, -0.5, 30.5, 31])
def test_s2_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_s2_weight_exactly_30_is_allowed():
    # 30kg: 基本 600 + (30-10)=20kg 分 2000 = 2600
    assert shipping_fee(1000, 30) == 2600


# S3: subtotal >= 5000 かつ離島でなければ送料 0
def test_s3_free_shipping_at_threshold():
    assert shipping_fee(5000, 1.0) == 0


def test_s3_free_shipping_above_threshold():
    assert shipping_fee(12345, 3.0) == 0


def test_s3_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1.0) == 600


# S4: それ以外の基本料金は 600
def test_s4_base_fee():
    assert shipping_fee(1000, 1.0) == 600


# S5: 10kg 超の分を 1kg 単位で切り上げ、1kg ごとに 100 加算
def test_s5_exactly_10kg_has_no_heavy_fee():
    assert shipping_fee(1000, 10) == 600


def test_s5_fraction_over_10kg_rounds_up():
    # 10.5kg → 超過 0.5kg → 切り上げ 1kg → +100
    assert shipping_fee(1000, 10.5) == 700


def test_s5_whole_kg_over_10_adds_per_kg():
    # 13kg → 超過 3kg → +300
    assert shipping_fee(1000, 13) == 900


# S6: 離島は 800 加算。離島は 5000 以上でも送料無料にならない
def test_s6_remote_adds_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_s6_remote_free_threshold_does_not_apply():
    assert shipping_fee(5000, 1.0, remote=True) == 600 + 800


# S7: 会員は S4〜S6 の額の 1 割引
def test_s7_member_discount_on_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_s7_member_discount_applies_after_remote_and_heavy():
    # 基本 600 + 重量 100 + 離島 800 = 1500 → 1 割引 1350
    assert shipping_fee(1000, 10.5, remote=True, member=True) == 1350


def test_s7_member_free_shipping_stays_zero():
    assert shipping_fee(6000, 1.0, member=True) == 0


# S8: 戻り値は int
def test_s8_returns_int():
    assert type(shipping_fee(1000, 1.5, remote=True, member=True)) is int
    assert type(shipping_fee(6000, 1.0)) is int
