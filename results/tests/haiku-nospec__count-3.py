import pytest

from fare import shipping_fee


# --- 送料無料 ---

def test_free_shipping_at_threshold():
    assert shipping_fee(5000, 1.0) == 0


def test_free_shipping_above_threshold():
    assert shipping_fee(12345, 3.0) == 0


def test_no_free_shipping_just_below_threshold():
    assert shipping_fee(4999, 1.0) == 600


def test_free_shipping_ignored_for_remote_area():
    # 離島は送料無料の対象外
    assert shipping_fee(5000, 1.0, remote=True) == 1400


# --- 基本料金と重量加算 ---

def test_base_fee_for_light_package():
    assert shipping_fee(1000, 1.0) == 600


def test_base_fee_at_heavy_limit_boundary():
    assert shipping_fee(1000, 10.0) == 600


def test_heavy_fee_rounds_up_partial_kg():
    # 10kg 超過分 0.5kg は 1kg 扱い
    assert shipping_fee(1000, 10.5) == 700


def test_heavy_fee_per_extra_kg():
    assert shipping_fee(1000, 12.0) == 800


def test_heavy_fee_at_max_weight():
    # 30kg: 超過 20kg * 100 = 2000 を加算
    assert shipping_fee(1000, 30.0) == 2600


# --- 離島加算・会員割引 ---

def test_remote_surcharge_added():
    assert shipping_fee(1000, 1.0, remote=True) == 1400


def test_member_discount_applied_to_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_member_discount_applied_after_heavy_fee():
    # 600 + 500 = 1100 -> 9割 = 990
    assert shipping_fee(1000, 15.0, member=True) == 990


def test_member_discount_applied_to_remote_fee():
    # 600 + 800 = 1400 -> 9割 = 1260
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


# --- 入力値の検証 ---

def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


@pytest.mark.parametrize("weight", [0, -1.0])
def test_non_positive_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_weight_over_max_raises():
    with pytest.raises(ValueError):
        shipping_fee(1000, 30.5)
