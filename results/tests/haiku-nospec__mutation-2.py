"""shipping_fee() のテスト。

定数(5000 円、600 円、10kg など)は import せず数値リテラルで書く。
定数を import すると、ミュータントで定数が変わった時にテストも同じ値を
参照してしまい、変異を検出できなくなるため。
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fare import shipping_fee  # noqa: E402


# --- 入力検証 -----------------------------------------------------------

def test_subtotal_zero_is_accepted():
    assert shipping_fee(0, 1) == 600


def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_weight_raises():
    with pytest.raises(ValueError):
        shipping_fee(100, 0)


def test_negative_weight_raises():
    with pytest.raises(ValueError):
        shipping_fee(100, -0.5)


def test_small_positive_weight_is_accepted():
    # 0 < weight < 1 でも有効(0 の境界を取り違えると弾かれる)
    assert shipping_fee(100, 0.5) == 600


def test_max_weight_is_accepted():
    assert shipping_fee(100, 30) == 2600


def test_just_over_max_weight_raises():
    with pytest.raises(ValueError):
        shipping_fee(100, 30.5)


def test_weight_31_raises():
    with pytest.raises(ValueError):
        shipping_fee(100, 31)


# --- 送料無料の判定 -----------------------------------------------------

def test_free_shipping_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_no_free_shipping_just_below_threshold():
    assert shipping_fee(4999, 1) == 600


def test_free_shipping_above_threshold():
    assert shipping_fee(10000, 1) == 0


def test_no_free_shipping_for_small_order():
    assert shipping_fee(100, 1) == 600


def test_remote_is_never_free_even_above_threshold():
    # 離島は送料無料の対象外。 600 + 離島料金 800
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_small_order_pays_surcharge():
    assert shipping_fee(100, 1, remote=True) == 1400


# --- 重量加算(10kg 超、1kg ごと切り上げ) ------------------------------

def test_weight_at_heavy_limit_has_no_extra_fee():
    assert shipping_fee(100, 10) == 600


def test_fractional_over_limit_rounds_up():
    # 10.5kg -> 超過 0.5kg -> 切り上げて 1kg 分
    assert shipping_fee(100, 10.5) == 700


def test_exactly_one_kg_over_limit():
    assert shipping_fee(100, 11) == 700


def test_just_past_one_kg_over_limit_rounds_up_to_two():
    assert shipping_fee(100, 11.01) == 800


def test_heavy_weight_adds_per_kg():
    assert shipping_fee(100, 20) == 1600


def test_heavy_weight_at_max():
    assert shipping_fee(100, 30) == 2600


def test_light_weight_has_no_heavy_fee():
    assert shipping_fee(100, 5) == 600


# --- 会員割引(10% 引き、整数計算) ---------------------------------------

def test_member_discount_on_base_fee():
    assert shipping_fee(100, 1, member=True) == 540


def test_member_discount_applies_after_heavy_and_remote():
    # (600 + 100 + 800) = 1500 -> 1500 * 0.9 = 1350
    assert shipping_fee(100, 11, remote=True, member=True) == 1350


def test_member_free_shipping_stays_free():
    assert shipping_fee(5000, 1, member=True) == 0


def test_member_remote_above_threshold_gets_discount():
    # 離島は無料にならず、 1400 に会員割引
    assert shipping_fee(5000, 1, remote=True, member=True) == 1260


def test_member_discount_returns_int():
    # 型注釈は -> int。 `//` を `/` に変えると float になるので検出する
    result = shipping_fee(100, 1, member=True)
    assert type(result) is int
    assert result == 540


def test_member_discount_on_heavy_fee_only_rounds_down():
    # 600 + 200 = 800 -> 800 * 9 // 10 = 720
    assert shipping_fee(100, 12, member=True) == 720
