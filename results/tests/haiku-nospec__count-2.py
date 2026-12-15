"""fare.shipping_fee のテスト。fare.py は変更しない。"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fare import shipping_fee  # noqa: E402


# --- 入力バリデーション ---

def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


@pytest.mark.parametrize("weight", [0, -0.5])
def test_non_positive_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_over_max_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, 30.1)


def test_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


# --- 送料無料しきい値 ---

def test_just_below_threshold_pays_base_fee():
    assert shipping_fee(4999, 1.0) == 600


def test_exactly_threshold_is_free():
    assert shipping_fee(5000, 1.0) == 0


def test_above_threshold_is_free():
    assert shipping_fee(12345, 3.0) == 0


def test_threshold_does_not_waive_remote_surcharge():
    # 離島は送料無料の対象外: 5000 円以上でも 600 + 800 = 1400
    assert shipping_fee(5000, 1.0, remote=True) == 1400


# --- 重量加算(10kg 超は 1kg ごとに 100 円、端数切り上げ) ---

def test_weight_at_limit_has_no_heavy_fee():
    assert shipping_fee(1000, 10) == 600


def test_fractional_overage_rounds_up():
    assert shipping_fee(1000, 10.5) == 700


def test_whole_kg_overage():
    assert shipping_fee(1000, 11) == 700


def test_max_weight_heavy_fee():
    # 30kg: 超過 20kg → 2000 円加算
    assert shipping_fee(1000, 30) == 2600


# --- 離島 ---

def test_remote_adds_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 1400


def test_remote_with_heavy_parcel():
    # 600 + 5kg 超過分 500 + 離島 800
    assert shipping_fee(1000, 15, remote=True) == 1900


# --- 会員割引(10% オフ、整数除算) ---

def test_member_discount_applies_to_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_member_discount_applies_after_heavy_fee():
    # (600 + 100) * 9 // 10 = 630
    assert shipping_fee(1000, 11, member=True) == 630


def test_member_discount_applies_after_remote_surcharge():
    # (600 + 800) * 9 // 10 = 1260
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


def test_member_gets_free_shipping_above_threshold():
    assert shipping_fee(5000, 1.0, member=True) == 0
