"""shipping_fee の仕様(SPEC.md の S1〜S8)を検証する。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_s1_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_s1_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg は (0, 30] のみ有効
@pytest.mark.parametrize("weight", [0, -1, -0.5])
def test_s2_weight_at_or_below_zero_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


@pytest.mark.parametrize("weight", [30.01, 30.5, 31])
def test_s2_weight_over_30_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


@pytest.mark.parametrize("weight", [0.5, 0.01, 30])
def test_s2_weight_in_range_is_accepted(weight):
    shipping_fee(1000, weight)  # 例外が出ないこと


# S3: subtotal >= 5000 かつ離島でなければ送料 0
def test_s3_threshold_exact_is_free():
    assert shipping_fee(5000, 1) == 0


def test_s3_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1) == 600


def test_s3_above_threshold_is_free():
    assert shipping_fee(10000, 1) == 0


def test_s3_free_shipping_is_not_affected_by_heavy_weight():
    # 送料 0 は重量超過の加算より優先される
    assert shipping_fee(5000, 11) == 0


# S4: 基本料金は 600
def test_s4_base_fee():
    assert shipping_fee(1000, 1) == 600


# S5: 重量 10 超の分を 1kg 単位で切り上げ、1kg ごとに 100 加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),    # ちょうど 10 は加算なし
        (10.5, 700),  # 0.5kg 超過 → 1kg 扱い
        (11, 700),
        (11.5, 800),  # 1.5kg 超過 → 2kg 扱い
        (12, 800),
        (20, 1600),   # 10kg 超過 → 1000 加算
        (20.5, 1700), # 10.5kg 超過 → 11kg 扱い
        (30, 2600),   # 20kg 超過 → 2000 加算
    ],
)
def test_s5_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


def test_s5_heavy_surcharge_is_integer():
    assert type(shipping_fee(1000, 10.5)) is int


# S6: 離島は 800 加算、離島は送料無料にならない
def test_s6_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_s6_remote_does_not_become_free_at_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_s6_remote_with_heavy_weight():
    # 600 + 100(11kg→1kg超過) + 800
    assert shipping_fee(1000, 11, remote=True) == 1500


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て
def test_s7_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_s7_member_discount_applies_after_remote_surcharge():
    # (600 + 800) の 1 割引 = 1260。割引を先にすると 1340 になるので区別できる
    assert shipping_fee(1000, 1, remote=True, member=True) == 1260


def test_s7_member_discount_applies_after_heavy_surcharge():
    # (600 + 100) の 1 割引 = 630
    assert shipping_fee(1000, 11, member=True) == 630


def test_s7_member_free_shipping_stays_zero():
    assert shipping_fee(5000, 1, member=True) == 0


def test_s7_member_discount_is_integer():
    assert type(shipping_fee(1000, 1, member=True)) is int


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((0, 1), {}),
        ((1000, 1), {}),
        ((5000, 1), {}),
        ((1000, 11.5), {}),
        ((1000, 1), {"remote": True}),
        ((1000, 1), {"member": True}),
        ((1000, 11.5), {"remote": True, "member": True}),
    ],
)
def test_s8_return_type_is_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
