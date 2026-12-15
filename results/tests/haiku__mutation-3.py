"""shipping_fee のテスト。SPEC.md の S1〜S8 に対応する。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError。0 は有効。
@pytest.mark.parametrize("subtotal", [-1, -5000])
def test_s1_negative_subtotal_raises(subtotal):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, 1)


def test_s1_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg が 0 以下、または 30 を超えると ValueError。30 ちょうどと 0 より大きい値は有効。
@pytest.mark.parametrize("weight", [0, 0.0, -1, -0.5])
def test_s2_non_positive_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(0, weight)


@pytest.mark.parametrize("weight", [30.5, 31, 100])
def test_s2_overweight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(0, weight)


@pytest.mark.parametrize("weight", [0.5, 0.0001, 1])
def test_s2_small_positive_weight_is_valid(weight):
    assert shipping_fee(0, weight) == 600


def test_s2_exactly_30kg_is_valid():
    # 30kg: 基本 600 + (30-10)=20kg 分 * 100 = 2600
    assert shipping_fee(0, 30) == 2600


# S3: subtotal >= 5000 かつ 離島でなければ送料 0。
@pytest.mark.parametrize("subtotal", [5000, 5001, 10_000_000])
def test_s3_free_shipping_at_or_above_threshold(subtotal):
    assert shipping_fee(subtotal, 1) == 0


def test_s3_just_below_threshold_is_not_free():
    assert shipping_fee(4999, 1) == 600


def test_s3_free_shipping_ignores_heavy_surcharge():
    # 送料無料なら重量加算もされない
    assert shipping_fee(5000, 20) == 0


# S4: 基本料金は 600。
def test_s4_base_fee():
    assert shipping_fee(0, 1) == 600
    assert shipping_fee(4999, 10) == 600


# S5: weight_kg が 10 を超えたら、超えた分を 1kg 単位に切り上げ、1kg ごとに 100 加算。
# 10 ちょうどは加算なし。
@pytest.mark.parametrize(
    ("weight", "expected"),
    [
        (10, 600),
        (10.0001, 700),
        (10.5, 700),
        (11, 700),
        (11.5, 800),
        (12, 800),
        (15, 1100),
        (20, 1600),
        (29.9, 2600),
        (30, 2600),
    ],
)
def test_s5_heavy_surcharge(weight, expected):
    assert shipping_fee(0, weight) == expected


def test_s5_heavy_surcharge_applies_when_not_free_only():
    assert shipping_fee(4999, 10.5) == 700


# S6: 離島は 800 加算。離島は subtotal >= 5000 でも送料無料にならない。
def test_s6_remote_surcharge():
    assert shipping_fee(0, 1, remote=True) == 1400


def test_s6_remote_is_not_free_at_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_s6_remote_is_not_free_far_above_threshold():
    assert shipping_fee(1_000_000, 1, remote=True) == 1400


def test_s6_remote_with_heavy_surcharge():
    # 600 + 5kg 分(ceil(15-10)=5)*100 + 800
    assert shipping_fee(0, 15, remote=True) == 1900


def test_s6_remote_false_is_same_as_default():
    assert shipping_fee(0, 15, remote=False) == shipping_fee(0, 15)
    assert shipping_fee(5000, 1, remote=False) == 0


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て。
def test_s7_member_discount_on_base_fee():
    assert shipping_fee(0, 1, member=True) == 540


def test_s7_member_discount_on_heavy_fee():
    # 1100 * 0.9 = 990
    assert shipping_fee(0, 15, member=True) == 990


def test_s7_member_discount_on_remote_fee():
    # (600 + 800) * 0.9 = 1260
    assert shipping_fee(0, 1, remote=True, member=True) == 1260


def test_s7_member_discount_on_remote_heavy_fee():
    # (600 + 500 + 800) * 0.9 = 1710
    assert shipping_fee(0, 15, remote=True, member=True) == 1710


def test_s7_member_free_shipping_stays_free():
    assert shipping_fee(5000, 1, member=True) == 0


def test_s7_member_is_not_free_when_remote():
    assert shipping_fee(5000, 1, remote=True, member=True) == 1260


@pytest.mark.parametrize(
    ("weight", "remote", "expected"),
    [
        (1, False, 540),
        (11, False, 630),
        (15, False, 990),
        (1, True, 1260),
    ],
)
def test_s7_member_exact_values(weight, remote, expected):
    assert shipping_fee(0, weight, remote=remote, member=True) == expected


# S8: 戻り値は int。
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((0, 1), {}),
        ((5000, 1), {}),
        ((0, 15), {}),
        ((0, 1), {"remote": True}),
        ((0, 1), {"member": True}),
        ((0, 15), {"remote": True, "member": True}),
        ((4999, 30), {"member": True}),
    ],
)
def test_s8_returns_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert type(result) is int
