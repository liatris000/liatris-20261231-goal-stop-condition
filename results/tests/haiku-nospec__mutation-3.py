import pytest

from fare import shipping_fee


# --- 基本料金 ---------------------------------------------------------------

def test_base_fee_for_small_light_order():
    assert shipping_fee(1000, 1.0) == 600


def test_result_is_always_int():
    # 戻り値は int 型であること(割引で / を使うと float になってしまうため)
    assert type(shipping_fee(1000, 1.0)) is int
    assert type(shipping_fee(1000, 1.0, member=True)) is int
    assert type(shipping_fee(1000, 12.5, remote=True, member=True)) is int
    assert type(shipping_fee(6000, 1.0)) is int


# --- 送料無料のしきい値 -----------------------------------------------------

def test_just_below_threshold_pays_shipping():
    assert shipping_fee(4999, 1.0) == 600


def test_exactly_threshold_is_free():
    assert shipping_fee(5000, 1.0) == 0


def test_above_threshold_is_free():
    assert shipping_fee(10000, 1.0) == 0


def test_free_shipping_ignores_weight_under_limit():
    assert shipping_fee(5000, 10.0) == 0


def test_free_shipping_applies_even_when_heavy():
    assert shipping_fee(5000, 30.0) == 0


def test_free_shipping_not_granted_to_remote_even_above_threshold():
    # 離島は送料無料の対象外。基本料金 + 離島加算
    assert shipping_fee(6000, 1.0, remote=True) == 600 + 800


# --- 小計のバリデーション ---------------------------------------------------

def test_subtotal_zero_is_allowed():
    assert shipping_fee(0, 1.0) == 600


def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


def test_large_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-5000, 1.0)


# --- 重量のバリデーション ---------------------------------------------------

def test_weight_zero_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, 0)


def test_negative_weight_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, -1.0)


def test_weight_above_max_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, 30.5)


def test_weight_just_above_one_is_allowed():
    assert shipping_fee(1000, 1.0) == 600
    assert shipping_fee(1000, 0.5) == 600


def test_weight_exactly_max_is_allowed():
    # 30kg: 10kg 超の 20kg 分 * 100 + 基本料金
    assert shipping_fee(1000, 30) == 600 + 20 * 100


def test_invalid_weight_raises_even_for_free_shipping_subtotal():
    with pytest.raises(ValueError):
        shipping_fee(10000, 0)


# --- 重量加算(10kg 超、1kg ごと、端数切り上げ) -------------------------------

def test_exactly_heavy_limit_has_no_surcharge():
    assert shipping_fee(1000, 10.0) == 600


def test_just_over_limit_adds_one_step():
    # 10.5kg -> 0.5 を切り上げて 1 段階
    assert shipping_fee(1000, 10.5) == 600 + 100


def test_fraction_is_rounded_up_not_down():
    # 11.1kg -> 1.1 を切り上げて 2 段階
    assert shipping_fee(1000, 11.1) == 600 + 200


def test_whole_kg_over_limit():
    # 11kg -> ちょうど 1 段階
    assert shipping_fee(1000, 11.0) == 600 + 100


def test_heavy_surcharge_scales_per_kg():
    # 12kg -> 2 段階
    assert shipping_fee(1000, 12) == 600 + 200


def test_just_under_limit_has_no_surcharge():
    assert shipping_fee(1000, 9.9) == 600


# --- 離島加算 ---------------------------------------------------------------

def test_remote_surcharge_on_small_order():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_remote_with_heavy_weight():
    # 12kg -> 2 段階 + 離島加算
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


def test_remote_false_is_same_as_default():
    assert shipping_fee(1000, 1.0, remote=False) == shipping_fee(1000, 1.0)


# --- 会員割引(10% 引き、整数の切り捨て) --------------------------------------

def test_member_discount_on_base_fee():
    # 600 * 9 // 10 = 540
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_member_discount_applied_after_remote_surcharge():
    # (600 + 800) * 9 // 10 = 1260。離島加算後に割引がかかる
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


def test_member_discount_applied_after_heavy_surcharge():
    # (600 + 100) * 9 // 10 = 630
    assert shipping_fee(1000, 10.5, member=True) == 630


def test_member_still_gets_free_shipping_over_threshold():
    assert shipping_fee(5000, 1.0, member=True) == 0


def test_member_false_is_same_as_default():
    assert shipping_fee(1000, 1.0, member=False) == 600


# --- 組み合わせ -------------------------------------------------------------

def test_all_surcharges_and_discount_together():
    # (600 + 200 + 800) * 9 // 10 = 1600 * 9 // 10 = 1440
    assert shipping_fee(1000, 12, remote=True, member=True) == 1440
