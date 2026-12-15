import pytest

from fare import shipping_fee


# --- 入力検証 -----------------------------------------------------------

def test_negative_subtotal_raises():
    with pytest.raises(ValueError, match="subtotal must be >= 0"):
        shipping_fee(-1, 1.0)


def test_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


@pytest.mark.parametrize("weight", [0, 0.0, -0.5, -1, 30.01, 31, 100])
def test_invalid_weight_raises(weight):
    with pytest.raises(ValueError, match="weight_kg must be in \\(0, 30\\]"):
        shipping_fee(1000, weight)


@pytest.mark.parametrize("weight", [0.01, 1, 30])
def test_valid_weight_boundaries_are_allowed(weight):
    # 30kg ちょうどは許可される(上限は含む)
    assert shipping_fee(1000, weight) > 0


def test_subtotal_checked_before_weight():
    with pytest.raises(ValueError, match="subtotal must be >= 0"):
        shipping_fee(-1, 0)


def test_weight_checked_even_when_free_shipping_applies():
    # 送料無料の条件を満たしていても重量の検証は行われる
    with pytest.raises(ValueError, match="weight_kg must be in"):
        shipping_fee(10000, 31)


# --- 基本料金と送料無料 ------------------------------------------------

def test_base_fee_for_small_light_order():
    assert shipping_fee(1000, 1.0) == 600


def test_below_threshold_pays_base_fee():
    assert shipping_fee(4999, 1.0) == 600


def test_at_threshold_is_free():
    assert shipping_fee(5000, 1.0) == 0


def test_above_threshold_is_free():
    assert shipping_fee(100000, 1.0) == 0


def test_free_shipping_ignores_heavy_surcharge():
    # 送料無料は重量加算より優先される
    assert shipping_fee(5000, 25.0) == 0


# --- 重量加算 ----------------------------------------------------------

def test_weight_at_heavy_limit_has_no_surcharge():
    assert shipping_fee(1000, 10) == 600


@pytest.mark.parametrize(
    "weight, expected",
    [
        (10.1, 700),   # 0.1kg 超過 → 1kg 分切り上げ
        (10.5, 700),
        (11, 700),     # ちょうど 1kg 超過
        (11.01, 800),  # 1.01kg 超過 → 2kg 分
        (12, 800),
        (20, 1600),
        (30, 2600),    # 上限 30kg: 20kg 超過 → 2000 円加算
    ],
)
def test_heavy_surcharge_rounds_up_per_kg(weight, expected):
    assert shipping_fee(1000, weight) == expected


# --- 離島(remote) -----------------------------------------------------

def test_remote_adds_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_remote_disables_free_shipping():
    assert shipping_fee(5000, 1.0, remote=True) == 1400


def test_remote_with_heavy_weight():
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


def test_remote_false_explicit_matches_default():
    assert shipping_fee(1000, 1.0, remote=False) == shipping_fee(1000, 1.0)


# --- 会員割引(member) -------------------------------------------------

def test_member_gets_ten_percent_off():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_member_discount_applies_to_heavy_fee():
    assert shipping_fee(1000, 12, member=True) == 720  # 800 * 0.9


def test_member_discount_applies_to_remote_fee():
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260  # 1400 * 0.9


def test_member_free_shipping_stays_free():
    assert shipping_fee(5000, 1.0, member=True) == 0


def test_member_false_explicit_matches_default():
    assert shipping_fee(1000, 1.0, member=False) == 600


def test_member_discount_uses_floor_division():
    # 600 * 9 // 10 = 540 (整数除算で切り捨て)
    result = shipping_fee(1000, 1.0, member=True)
    assert isinstance(result, int)
    assert result == 540
