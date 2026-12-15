"""shipping_fee のテスト。SPEC.md の S1〜S8 に対応させている。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError, match="subtotal"):
        shipping_fee(-1, 1.0)


def test_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1.0) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError
@pytest.mark.parametrize("weight", [0, 0.0, -0.5, -1])
def test_non_positive_weight_raises(weight):
    with pytest.raises(ValueError, match="weight_kg"):
        shipping_fee(1000, weight)


@pytest.mark.parametrize("weight", [30.000001, 31, 100])
def test_weight_over_max_raises(weight):
    with pytest.raises(ValueError, match="weight_kg"):
        shipping_fee(1000, weight)


def test_weight_exactly_max_is_allowed():
    # 30kg ちょうどは有効: 10kg 超の 20kg 分 = 20 * 100 を加算
    assert shipping_fee(1000, 30) == 600 + 20 * 100


def test_tiny_positive_weight_is_allowed():
    assert shipping_fee(1000, 0.001) == 600


# S3: subtotal >= 5000 かつ非離島なら送料 0
def test_free_shipping_at_threshold():
    assert shipping_fee(5000, 1.0) == 0


def test_free_shipping_above_threshold():
    assert shipping_fee(10000, 3.0) == 0


def test_just_below_threshold_is_not_free():
    assert shipping_fee(4999, 1.0) == 600


def test_free_shipping_ignores_heavy_weight():
    # 送料無料判定は重量超過料金より先に行われる
    assert shipping_fee(5000, 30) == 0


def test_free_shipping_ignores_member_discount():
    assert shipping_fee(5000, 1.0, member=True) == 0


# S4: 基本料金は 600
def test_base_fee_for_light_package():
    assert shipping_fee(1000, 1.0) == 600


# S5: 10kg 超は超過分を 1kg 単位に切り上げ、1kg ごとに 100 加算
def test_exactly_10kg_has_no_heavy_surcharge():
    assert shipping_fee(1000, 10) == 600


def test_just_over_10kg_rounds_up_to_one_kg():
    assert shipping_fee(1000, 10.000001) == 600 + 100


def test_heavy_surcharge_whole_kg():
    assert shipping_fee(1000, 12) == 600 + 2 * 100


def test_heavy_surcharge_fractional_kg_rounds_up():
    # 12.5kg: 超過 2.5kg -> 3kg 分
    assert shipping_fee(1000, 12.5) == 600 + 3 * 100


def test_heavy_surcharge_with_fraction_just_above_whole_kg():
    # 11.2kg: 超過 1.2kg -> 2kg 分
    assert shipping_fee(1000, 11.2) == 600 + 2 * 100


# S6: 離島は 800 加算。離島は送料無料にならない
def test_remote_adds_surcharge():
    assert shipping_fee(1000, 1.0, remote=True) == 600 + 800


def test_remote_at_threshold_is_not_free():
    assert shipping_fee(5000, 1.0, remote=True) == 600 + 800


def test_remote_far_above_threshold_is_not_free():
    assert shipping_fee(20000, 2.0, remote=True) == 600 + 800


def test_remote_with_heavy_weight():
    assert shipping_fee(1000, 13, remote=True) == 600 + 3 * 100 + 800


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て
def test_member_discount_on_base_fee():
    assert shipping_fee(1000, 1.0, member=True) == 540  # 600 * 9 // 10


def test_member_discount_applies_to_remote_surcharge():
    assert shipping_fee(1000, 1.0, remote=True, member=True) == (600 + 800) * 9 // 10


def test_member_discount_applies_to_heavy_surcharge():
    assert shipping_fee(1000, 13, member=True) == (600 + 300) * 9 // 10


def test_member_discount_all_options():
    assert shipping_fee(1000, 13, remote=True, member=True) == (600 + 300 + 800) * 9 // 10


def test_member_not_applied_when_free_shipping():
    # 無料の場合は会員割引を適用しても 0 のまま
    assert shipping_fee(6000, 1.0, member=False) == 0
    assert shipping_fee(6000, 1.0, member=True) == 0


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args,kwargs",
    [
        ((1000, 1.0), {}),
        ((1000, 13), {"remote": True}),
        ((1000, 13.5), {"member": True}),
        ((5000, 1.0), {}),
        ((1000, 1.0), {"remote": True, "member": True}),
    ],
)
def test_return_type_is_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert type(result) is int
