"""fare.shipping_fee のテスト。fare.py 自体は変更しない。"""

import pytest

from fare import shipping_fee


# --- 入力バリデーション -------------------------------------------------

def test_negative_subtotal_raises():
    with pytest.raises(ValueError, match="subtotal must be >= 0"):
        shipping_fee(-1, 1.0)


def test_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


@pytest.mark.parametrize("weight", [0, -0.5, -10, 30.01, 31, 100])
def test_out_of_range_weight_raises(weight):
    with pytest.raises(ValueError, match="weight_kg must be in"):
        shipping_fee(1000, weight)


@pytest.mark.parametrize("weight", [0.001, 1, 30])
def test_weight_boundaries_accepted(weight):
    assert shipping_fee(1000, weight) > 0


# --- 送料無料しきい値 --------------------------------------------------

def test_free_shipping_at_exact_threshold():
    assert shipping_fee(5000, 1.0) == 0


def test_free_shipping_above_threshold():
    assert shipping_fee(12345, 2.0) == 0


def test_no_free_shipping_just_below_threshold():
    assert shipping_fee(4999, 1.0) == 600


def test_free_shipping_ignores_weight_surcharge():
    assert shipping_fee(5000, 30) == 0


def test_free_shipping_not_applied_to_remote():
    # 離島は送料無料の対象外: 基本料 600 + 離島料金 800
    assert shipping_fee(5000, 1.0, remote=True) == 1400


# --- 基本料金と重量加算 ------------------------------------------------

def test_base_fee_small_light_order():
    assert shipping_fee(1000, 1.0) == 600


def test_weight_exactly_heavy_limit_has_no_surcharge():
    assert shipping_fee(1000, 10) == 600


@pytest.mark.parametrize(
    "weight, expected",
    [
        (10.5, 700),   # 超過 0.5kg -> 切り上げ 1kg 分
        (11, 700),     # ちょうど 1kg 超過
        (11.01, 800),  # 端数あり -> 切り上げで 2kg 分
        (12, 800),
        (20, 1600),
        (30, 2600),    # 上限: 超過 20kg 分 + 基本料
    ],
)
def test_heavy_surcharge_rounds_up_per_kg(weight, expected):
    assert shipping_fee(1000, weight) == expected


# --- 離島 (remote) -----------------------------------------------------

def test_remote_adds_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 1400


def test_remote_with_heavy_weight_adds_both():
    # 600 + 100 (11kg 目の 1kg 分) + 800
    assert shipping_fee(1000, 11, remote=True) == 1500


# --- 会員割引 ----------------------------------------------------------

def test_member_discount_applies_to_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540  # 600 * 0.9


def test_member_discount_applies_after_heavy_surcharge():
    assert shipping_fee(1000, 11, member=True) == 630  # 700 * 0.9


def test_member_discount_applies_after_remote_surcharge():
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260  # 1400 * 0.9


def test_member_free_shipping_stays_zero():
    assert shipping_fee(5000, 1.0, member=True) == 0


# --- 引数の受け渡し ----------------------------------------------------

def test_keyword_arguments_match_positional():
    assert shipping_fee(subtotal=1000, weight_kg=11, remote=True, member=True) == (
        shipping_fee(1000, 11, True, True)
    )
