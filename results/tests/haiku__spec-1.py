"""shipping_fee の仕様 (SPEC.md S1〜S8) のテスト。

テスト名の先頭に SPEC の項目番号を付けている。
"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_s1_negative_subtotal_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1.0)


def test_s1_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError(30 ちょうどは有効)
def test_s2_zero_weight_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(1000, 0)


def test_s2_negative_weight_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(1000, -0.5)


def test_s2_weight_over_30_raises_value_error():
    with pytest.raises(ValueError):
        shipping_fee(1000, 30.1)


def test_s2_weight_exactly_30_is_valid():
    # 30kg: 600 + ceil(30 - 10) * 100 = 2600
    assert shipping_fee(1000, 30) == 2600


# S3: subtotal >= 5000 かつ離島でなければ送料 0
def test_s3_subtotal_at_threshold_is_free_shipping():
    assert shipping_fee(5000, 1.0) == 0


def test_s3_subtotal_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1.0) == 600


def test_s3_free_shipping_stays_zero_for_member():
    assert shipping_fee(5000, 1.0, member=True) == 0


# S4: それ以外の基本料金は 600
def test_s4_base_fee_is_600():
    assert shipping_fee(1000, 1.0) == 600


def test_s4_weight_exactly_10_has_base_fee_only():
    assert shipping_fee(1000, 10) == 600


# S5: weight_kg が 10 を超えたら、超えた分を 1kg 単位に切り上げ、1kg ごとに 100 加算
def test_s5_weight_just_over_10_adds_one_step():
    # 10.5kg -> 超過 0.5kg を切り上げて 1kg -> +100
    assert shipping_fee(1000, 10.5) == 700


def test_s5_whole_kg_over_10_adds_per_kg():
    # 11kg -> 超過 1kg -> +100 / 12kg -> 超過 2kg -> +200
    assert shipping_fee(1000, 11) == 700
    assert shipping_fee(1000, 12) == 800


def test_s5_fractional_excess_rounds_up_to_next_kg():
    # 12.3kg -> 超過 2.3kg -> 切り上げて 3kg -> +300
    assert shipping_fee(1000, 12.3) == 900


# S6: 離島(remote=True)は 800 加算。subtotal >= 5000 でも送料無料にならない
def test_s6_remote_adds_800():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_s6_remote_with_large_subtotal_is_not_free():
    assert shipping_fee(5000, 1.0, remote=True) == 1400


def test_s6_remote_with_heavy_package_adds_both_surcharges():
    # 12.3kg -> 600 + 300 + 800
    assert shipping_fee(1000, 12.3, remote=True) == 1700


# S7: member=True は S4〜S6 で出した額の 1 割引、1 円未満は切り捨て
def test_s7_member_gets_10_percent_off_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_s7_member_discount_applies_after_remote_surcharge():
    # (600 + 800) * 0.9 = 1260
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


def test_s7_member_discount_applies_after_heavy_surcharge():
    # 600 + 300 = 900 -> 810
    assert shipping_fee(1000, 12.3, member=True) == 810


def test_s7_member_discount_on_whole_kg_surcharge():
    # 11kg -> 600 + 100 = 700 -> 630
    assert shipping_fee(1000, 11, member=True) == 630


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((0, 1.0), {}),
        ((5000, 1.0), {}),
        ((1000, 12.3), {"remote": True}),
        ((1000, 12.3), {"member": True}),
        ((1000, 1.0), {"remote": True, "member": True}),
    ],
)
def test_s8_return_value_is_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert type(result) is int
