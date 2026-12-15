"""fare.shipping_fee のテスト。

ミュータントを殺すため、各分岐の境界値と、加算・乗算・除算の結果が
正確に分かる値を検査する。
"""

import pytest

from fare import shipping_fee


# --- 入力検証 -----------------------------------------------------------

def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


def test_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


@pytest.mark.parametrize("weight", [0, -0.5, -1])
def test_non_positive_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_just_above_zero_is_allowed():
    assert shipping_fee(1000, 0.5) == 600


def test_max_weight_is_allowed():
    # 30kg 丁度は許可。(10, 30] の加算は 20kg 超過 → 20 * 100 = 2000
    assert shipping_fee(1000, 30) == 600 + 20 * 100


@pytest.mark.parametrize("weight", [30.5, 31, 100])
def test_over_max_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


# --- 送料無料しきい値 ---------------------------------------------------

def test_just_below_free_threshold_charges_fee():
    assert shipping_fee(4999, 1.0) == 600


def test_exactly_free_threshold_is_free():
    assert shipping_fee(5000, 1.0) == 0


def test_above_free_threshold_is_free():
    assert shipping_fee(5001, 1.0) == 0


def test_free_shipping_not_applied_to_remote():
    assert shipping_fee(5000, 1.0, remote=True) == 600 + 800


def test_remote_below_threshold_pays_surcharge():
    assert shipping_fee(100, 1.0, remote=True) == 600 + 800


def test_non_remote_small_order_not_free_regardless_of_remote_flag_default():
    # remote の既定値は False。小額は送料がかかる。
    assert shipping_fee(100, 1.0) == 600


# --- 重量加算 -----------------------------------------------------------

def test_weight_below_heavy_limit_has_no_extra():
    assert shipping_fee(1000, 5) == 600


def test_weight_exactly_heavy_limit_has_no_extra():
    assert shipping_fee(1000, 10) == 600


def test_weight_just_over_heavy_limit_rounds_up_to_one_kg():
    # 10.5kg → 超過 0.5 は切り上げて 1kg 分
    assert shipping_fee(1000, 10.5) == 600 + 100


def test_weight_one_kg_over_is_one_kg_fee():
    assert shipping_fee(1000, 11) == 600 + 100


def test_weight_fractional_multiple_rounds_up():
    # 超過 2.2kg → 3kg 分
    assert shipping_fee(1000, 12.2) == 600 + 3 * 100


def test_weight_whole_kg_multiple():
    # 超過 5kg → 500
    assert shipping_fee(1000, 15) == 600 + 500


def test_weight_heavy_is_not_free_fee_is_additive():
    # 重量加算と送料無料の組み合わせ(無料なら 0 のまま)
    assert shipping_fee(5000, 15) == 0


def test_weight_heavy_plus_remote_adds_both():
    assert shipping_fee(1000, 15, remote=True) == 600 + 500 + 800


# --- 会員割引 -----------------------------------------------------------

def test_member_discount_applies_ten_percent_off_base():
    # 600 * 9 / 10 = 540
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_member_discount_applies_to_heavy_and_remote_fee():
    # (600 + 500 + 800) = 1900 → 1900 * 9 // 10 = 1710
    assert shipping_fee(1000, 15, remote=True, member=True) == 1710


def test_member_discount_result_is_integer_type():
    result = shipping_fee(1000, 1.0, member=True)
    assert type(result) is int
    assert result == 540


def test_member_free_order_stays_zero():
    assert shipping_fee(6000, 1.0, member=True) == 0


def test_non_member_result_is_integer_type():
    result = shipping_fee(1000, 1.0)
    assert type(result) is int
    assert result == 600


# --- 組み合わせ ---------------------------------------------------------

def test_all_components_remote_heavy_member_small_order():
    # 600 + (ceil(20-10)=10 → 1000) + 800 = 2400 → 2400 * 9 // 10 = 2160
    assert shipping_fee(1000, 20, remote=True, member=True) == 2160


def test_remote_free_threshold_does_not_zero_fee_and_member_applies():
    assert shipping_fee(5000, 1.0, remote=True, member=True) == 1260
