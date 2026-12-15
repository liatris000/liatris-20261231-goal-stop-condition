import pytest

from fare import shipping_fee


# --- 送料無料 ---------------------------------------------------------------

def test_free_shipping_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_free_shipping_above_threshold():
    assert shipping_fee(10000, 1) == 0


def test_no_free_shipping_just_below_threshold():
    assert shipping_fee(4999, 1) == 600


def test_remote_area_is_not_free_even_above_threshold():
    assert shipping_fee(5000, 1, remote=True) == 600 + 800


# --- 基本料金・重量加算 -----------------------------------------------------

def test_base_fee_for_small_order():
    assert shipping_fee(1000, 1) == 600


def test_zero_subtotal_pays_base_fee():
    assert shipping_fee(0, 1) == 600


def test_weight_exactly_at_limit_has_no_heavy_surcharge():
    assert shipping_fee(1000, 10) == 600


def test_heavy_surcharge_rounds_up_partial_kg():
    # 10.5kg -> 超過 0.5kg を切り上げて 1kg 分 = +100
    assert shipping_fee(1000, 10.5) == 600 + 100


def test_heavy_surcharge_per_kg_over_limit():
    # 15kg -> 超過 5kg = +500
    assert shipping_fee(1000, 15) == 600 + 500


def test_heavy_surcharge_at_max_weight():
    # 30kg -> 超過 20kg = +2000
    assert shipping_fee(1000, 30) == 600 + 2000


# --- 離島 ------------------------------------------------------------------

def test_remote_surcharge_light_order():
    assert shipping_fee(1000, 1, remote=True) == 600 + 800


def test_remote_surcharge_with_heavy_weight():
    # 12kg -> +200, 離島 +800
    assert shipping_fee(0, 12, remote=True) == 600 + 200 + 800


# --- 会員割引 --------------------------------------------------------------

def test_member_discount_applies_ten_percent():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_discount_with_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True, member=True) == 1260


def test_member_discount_with_heavy_surcharge():
    # (600 + 500) * 0.9 = 990
    assert shipping_fee(1000, 15, member=True) == 990


def test_member_still_gets_free_shipping_above_threshold():
    assert shipping_fee(5000, 1, member=True) == 0


# --- 入力検証 --------------------------------------------------------------

def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


@pytest.mark.parametrize("weight", [0, -1, 30.5, 31])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)
