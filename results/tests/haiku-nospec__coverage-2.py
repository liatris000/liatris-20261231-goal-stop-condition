import pytest

from fare import (
    BASE_FEE,
    FREE_THRESHOLD,
    HEAVY_FEE_PER_KG,
    HEAVY_LIMIT_KG,
    MAX_WEIGHT_KG,
    REMOTE_SURCHARGE,
    shipping_fee,
)


# --- 入力検証 -------------------------------------------------------------

@pytest.mark.parametrize("subtotal", [-1, -5000])
def test_negative_subtotal_raises(subtotal):
    with pytest.raises(ValueError, match="subtotal must be >= 0"):
        shipping_fee(subtotal, 1.0)


def test_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == BASE_FEE


@pytest.mark.parametrize("weight", [0, 0.0, -0.1, -1])
def test_non_positive_weight_raises(weight):
    with pytest.raises(ValueError, match=r"weight_kg must be in \(0, 30\]"):
        shipping_fee(0, weight)


@pytest.mark.parametrize("weight", [MAX_WEIGHT_KG + 0.01, 31, 100])
def test_over_max_weight_raises(weight):
    with pytest.raises(ValueError, match=r"weight_kg must be in \(0, 30\]"):
        shipping_fee(0, weight)


def test_subtotal_is_checked_before_weight():
    with pytest.raises(ValueError, match="subtotal must be >= 0"):
        shipping_fee(-1, 0)


def test_max_weight_is_accepted():
    # 30kg は上限ちょうどなので有効。超過分 20kg × 100 円が加算される。
    assert shipping_fee(0, MAX_WEIGHT_KG) == BASE_FEE + 20 * HEAVY_FEE_PER_KG


def test_tiny_positive_weight_is_accepted():
    assert shipping_fee(0, 0.001) == BASE_FEE


# --- 無料送料 ---------------------------------------------------------------

def test_free_shipping_at_threshold():
    assert shipping_fee(FREE_THRESHOLD, 1.0) == 0


def test_free_shipping_above_threshold():
    assert shipping_fee(FREE_THRESHOLD + 1, 1.0) == 0


def test_no_free_shipping_just_below_threshold():
    assert shipping_fee(FREE_THRESHOLD - 1, 1.0) == BASE_FEE


def test_free_shipping_ignores_heavy_weight():
    assert shipping_fee(FREE_THRESHOLD, MAX_WEIGHT_KG) == 0


def test_free_shipping_is_not_applied_to_remote():
    # 離島は無料送料の対象外。
    assert shipping_fee(FREE_THRESHOLD, 1.0, remote=True) == BASE_FEE + REMOTE_SURCHARGE


def test_free_shipping_is_not_applied_to_remote_even_when_member():
    assert shipping_fee(FREE_THRESHOLD, 1.0, remote=True, member=True) == (
        (BASE_FEE + REMOTE_SURCHARGE) * 9 // 10
    )


# --- 基本料金と重量加算 -------------------------------------------------------

def test_base_fee_for_light_package():
    assert shipping_fee(0, 1.0) == BASE_FEE


def test_weight_exactly_at_heavy_limit_has_no_surcharge():
    assert shipping_fee(0, HEAVY_LIMIT_KG) == BASE_FEE


@pytest.mark.parametrize(
    "weight, extra_kg",
    [
        (HEAVY_LIMIT_KG + 0.5, 1),   # 10.5kg -> 端数切り上げで 1kg 分
        (HEAVY_LIMIT_KG + 1, 1),     # 11kg   -> ちょうど 1kg 分
        (HEAVY_LIMIT_KG + 1.01, 2),  # 11.01kg -> 2kg 分に切り上げ
        (HEAVY_LIMIT_KG + 2, 2),     # 12kg   -> 2kg 分
        (MAX_WEIGHT_KG, 20),         # 30kg   -> 20kg 分
    ],
)
def test_heavy_surcharge_rounds_up_per_kg(weight, extra_kg):
    assert shipping_fee(0, weight) == BASE_FEE + extra_kg * HEAVY_FEE_PER_KG


# --- 離島(remote) ----------------------------------------------------------

def test_remote_adds_surcharge():
    assert shipping_fee(0, 1.0, remote=True) == BASE_FEE + REMOTE_SURCHARGE


def test_remote_with_heavy_weight_adds_both_surcharges():
    assert shipping_fee(0, 11, remote=True) == (
        BASE_FEE + HEAVY_FEE_PER_KG + REMOTE_SURCHARGE
    )


# --- 会員割引 ---------------------------------------------------------------

def test_member_discount_on_base_fee():
    assert shipping_fee(0, 1.0, member=True) == BASE_FEE * 9 // 10  # 540


def test_member_discount_applies_after_heavy_surcharge():
    # (600 + 100) * 0.9 = 630。割引前に重量加算が入ること。
    assert shipping_fee(0, 11, member=True) == 630


def test_member_discount_applies_after_remote_surcharge():
    assert shipping_fee(0, 1.0, remote=True, member=True) == (
        (BASE_FEE + REMOTE_SURCHARGE) * 9 // 10  # 1260
    )


def test_member_free_shipping_stays_zero():
    assert shipping_fee(FREE_THRESHOLD, 1.0, member=True) == 0


def test_no_member_flag_means_no_discount():
    assert shipping_fee(0, 1.0, member=False) == BASE_FEE
