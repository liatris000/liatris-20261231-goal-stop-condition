"""shipping_fee のテスト。仕様は SPEC.md (S1〜S8) に従う。"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from fare import shipping_fee  # noqa: E402


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


def test_zero_subtotal_is_allowed():
    # 0 は負ではないので有効。基本料金が掛かる
    assert shipping_fee(0, 1.0) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError
def test_zero_weight_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, 0)


def test_negative_weight_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, -0.5)


def test_weight_over_30_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, 30.1)


def test_weight_exactly_30_is_allowed():
    # 30 ちょうどは有効。超過分 20kg -> 2000 加算、基本料金 600 で 2600
    assert shipping_fee(1000, 30) == 2600


# S3: subtotal が 5000 以上で、離島でなければ送料 0
def test_free_shipping_at_threshold():
    assert shipping_fee(5000, 1.0) == 0


def test_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1.0) == 600


def test_free_shipping_ignores_heavy_weight():
    # 送料無料は重量の加算より優先される
    assert shipping_fee(10000, 25) == 0


# S4: 基本料金は 600
def test_base_fee_is_600():
    assert shipping_fee(1000, 5.0) == 600


# S5: weight_kg が 10 を超えたら、超過分を 1kg 単位に切り上げて 1kg ごと 100 加算
def test_exactly_10kg_has_no_heavy_surcharge():
    assert shipping_fee(1000, 10) == 600


def test_fraction_over_10kg_rounds_up_to_one_kg():
    # 10.5kg -> 超過 0.5kg を切り上げて 1kg -> +100
    assert shipping_fee(1000, 10.5) == 700


def test_just_over_10kg_rounds_up_to_one_kg():
    assert shipping_fee(1000, 10.000001) == 700


def test_whole_kg_over_10_adds_100_per_kg():
    # 12kg -> 超過 2kg -> +200
    assert shipping_fee(1000, 12) == 800


def test_11kg_is_one_kg_over():
    assert shipping_fee(1000, 11) == 700


# S6: 離島は +800。離島は 5000 以上でも送料無料にならない
def test_remote_adds_800():
    assert shipping_fee(1000, 1.0, remote=True) == 1400


def test_remote_does_not_get_free_shipping_at_threshold():
    assert shipping_fee(5000, 1.0, remote=True) == 1400


def test_remote_with_heavy_weight_adds_both_surcharges():
    # 基本 600 + 超過 1kg(100) + 離島(800) = 1500
    assert shipping_fee(1000, 11, remote=True) == 1500


# S7: 会員は S4〜S6 で出した額の 1 割引、1 円未満は切り捨て
def test_member_gets_10_percent_off_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_member_discount_applies_to_heavy_surcharge():
    # 700 -> 630
    assert shipping_fee(1000, 10.5, member=True) == 630


def test_member_discount_applies_to_remote_surcharge():
    # 1400 -> 1260
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


def test_member_free_shipping_stays_zero():
    assert shipping_fee(5000, 1.0, member=True) == 0


# S8: 戻り値は int
def test_return_type_is_int():
    result = shipping_fee(1000, 10.5, remote=True, member=True)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


def test_return_type_is_int_for_free_shipping():
    assert isinstance(shipping_fee(6000, 1.0), int)
