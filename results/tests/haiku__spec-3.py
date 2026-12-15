"""shipping_fee の仕様テスト (SPEC.md の S1〜S8 に対応)。

テスト名の s1〜s8 が SPEC.md の項目番号に対応する。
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
    assert shipping_fee(1000, 30) == 600 + 20 * 100


# S3: subtotal が 5000 以上で、離島でなければ送料は 0
def test_s3_subtotal_at_threshold_is_free_shipping():
    assert shipping_fee(5000, 1.0) == 0


def test_s3_subtotal_above_threshold_is_free_shipping():
    assert shipping_fee(12345, 3.0) == 0


def test_s3_subtotal_just_below_threshold_is_charged():
    assert shipping_fee(4999, 1.0) == 600


# S4: それ以外の基本料金は 600
def test_s4_base_fee_is_600_for_light_mainland_order():
    assert shipping_fee(1000, 1.0) == 600


def test_s4_base_fee_applies_at_exactly_10kg():
    assert shipping_fee(1000, 10) == 600


# S5: weight_kg が 10 を超えたら、超えた分を 1kg 単位に切り上げ、1kg ごとに 100 加算
#     (10 ちょうどは加算なし)
def test_s5_weight_exactly_10_has_no_surcharge():
    assert shipping_fee(1000, 10.0) == 600


def test_s5_weight_just_over_10_rounds_up_to_one_kg_step():
    assert shipping_fee(1000, 10.1) == 600 + 100


def test_s5_weight_exactly_11_is_one_step():
    assert shipping_fee(1000, 11) == 600 + 100


def test_s5_weight_11_point_5_rounds_up_to_two_steps():
    assert shipping_fee(1000, 11.5) == 600 + 200


def test_s5_weight_12_is_two_steps():
    assert shipping_fee(1000, 12) == 600 + 200


def test_s5_heavy_weight_adds_100_per_kg():
    assert shipping_fee(1000, 25) == 600 + 15 * 100


# S6: 離島(remote=True)は 800 加算。離島は subtotal が 5000 以上でも送料無料にならない
def test_s6_remote_adds_800_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_s6_remote_with_heavy_weight_adds_both_surcharges():
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


def test_s6_remote_is_not_free_even_at_threshold():
    assert shipping_fee(5000, 1.0, remote=True) == 600 + 800


def test_s6_remote_is_not_free_well_above_threshold():
    assert shipping_fee(20000, 1.0, remote=True) == 600 + 800


# S7: 会員(member=True)は S4〜S6 で出した額の 1 割引。1 円未満は切り捨て
def test_s7_member_gets_10_percent_off_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540


def test_s7_member_discount_applies_to_heavy_surcharge():
    # 600 + 100 = 700 -> 630
    assert shipping_fee(1000, 11, member=True) == 630


def test_s7_member_discount_applies_to_remote_surcharge():
    # 600 + 800 = 1400 -> 1260
    assert shipping_fee(1000, 1.0, remote=True, member=True) == 1260


def test_s7_member_discount_result_is_whole_yen_for_combined_surcharges():
    # 600 + 100 + 800 = 1500 -> 1350 (端数なし)。
    # 基本料金・重量加算・離島加算はいずれも 100 円単位のため、
    # 公開 API の入力範囲では 1 円未満の端数は発生しない。
    assert shipping_fee(1000, 11, remote=True, member=True) == 1350


def test_s7_member_free_shipping_stays_zero():
    assert shipping_fee(5000, 1.0, member=True) == 0


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((0, 1.0), {}),
        ((1000, 1.0), {}),
        ((5000, 1.0), {}),
        ((1000, 11), {}),
        ((1000, 1.0), {"remote": True}),
        ((1000, 1.0), {"member": True}),
        ((1000, 11.5, True, True), {}),
    ],
)
def test_s8_return_value_is_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert isinstance(result, int)
    assert not isinstance(result, bool)
