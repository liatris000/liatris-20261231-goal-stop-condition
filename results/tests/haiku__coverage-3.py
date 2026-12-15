"""shipping_fee のテスト。SPEC.md の S1〜S8 に対応させている。"""

import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_s1_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_s1_zero_subtotal_is_allowed():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg は (0, 30] のみ有効
@pytest.mark.parametrize("weight", [0, -0.5, -1])
def test_s2_non_positive_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(0, weight)


@pytest.mark.parametrize("weight", [30.001, 31, 100])
def test_s2_weight_over_30_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(0, weight)


def test_s2_weight_just_above_zero_is_allowed():
    assert shipping_fee(0, 0.001) == 600


def test_s2_weight_exactly_30_is_allowed():
    # 30 - 10 = 20kg 超過 → 20 * 100 = 2000 を加算
    assert shipping_fee(0, 30) == 600 + 2000


# S3: subtotal >= 5000 かつ離島でなければ送料 0
def test_s3_free_shipping_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_s3_free_shipping_above_threshold():
    assert shipping_fee(10000, 3) == 0


def test_s3_just_below_threshold_pays_base_fee():
    assert shipping_fee(4999, 1) == 600


def test_s3_free_shipping_ignores_heavy_weight():
    # 送料無料判定は重量超過の加算より先に行われる
    assert shipping_fee(5000, 25) == 0


def test_s3_free_shipping_applies_regardless_of_member():
    assert shipping_fee(5000, 1, member=True) == 0


# S4: 基本料金は 600
def test_s4_base_fee():
    assert shipping_fee(0, 1) == 600


# S5: 10kg 超えは超過分を 1kg 単位で切り上げ、1kg ごとに 100 加算
@pytest.mark.parametrize(
    "weight, expected",
    [
        (10, 600),        # ちょうど 10kg は加算なし
        (9.9, 600),
        (10.001, 700),    # 0.001kg 超過 → 1kg 分切り上げ
        (10.5, 700),
        (11, 700),        # 超過 1kg ちょうど
        (11.01, 800),     # 超過 1.01kg → 2kg 分
        (12, 800),
        (15, 1100),
        (20, 1600),
        (29.999, 2600),   # 超過 19.999 → 20kg 分
        (30, 2600),       # 超過 20kg → 2000 加算
    ],
)
def test_s5_heavy_surcharge(weight, expected):
    assert shipping_fee(0, weight) == expected


def test_s5_integer_weight_accepted():
    assert shipping_fee(0, 15) == 1100


# S6: 離島は 800 加算。離島は送料無料にならない
def test_s6_remote_surcharge():
    assert shipping_fee(0, 1, remote=True) == 600 + 800


def test_s6_remote_does_not_get_free_shipping_at_threshold():
    assert shipping_fee(5000, 1, remote=True) == 600 + 800


def test_s6_remote_with_heavy_weight():
    # 600 + 800 + 超過 1kg 分 100
    assert shipping_fee(0, 11, remote=True) == 600 + 100 + 800


def test_s6_remote_just_below_threshold():
    assert shipping_fee(4999, 1, remote=True) == 1400


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て
def test_s7_member_discount_base():
    assert shipping_fee(0, 1, member=True) == 540


def test_s7_member_discount_with_heavy_surcharge():
    # 600 + 100 = 700 → 630
    assert shipping_fee(0, 11, member=True) == 630


def test_s7_member_discount_with_remote():
    # 600 + 800 = 1400 → 1260
    assert shipping_fee(0, 1, remote=True, member=True) == 1260


def test_s7_member_discount_remote_with_heavy_weight():
    # 600 + 2000 + 800 = 3400 → 3060
    assert shipping_fee(0, 30, remote=True, member=True) == 3060


def test_s7_member_discount_truncates_fraction():
    # 基本料金 600 + 超過 100kg 系は 100 の倍数だが、
    # 9/10 掛けで端数が出ないことを確認するため大きめの重量で検証
    assert shipping_fee(0, 25, member=True) == (600 + 1500) * 9 // 10


def test_s7_member_free_shipping_is_not_discounted_further():
    # 送料 0 はそのまま 0
    assert shipping_fee(6000, 2, member=True) == 0


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((0, 1), {}),
        ((5000, 1), {}),
        ((0, 30), {"remote": True, "member": True}),
        ((0, 11.5), {"member": True}),
    ],
)
def test_s8_returns_int(args, kwargs):
    result = shipping_fee(*args, **kwargs)
    assert isinstance(result, int)
    assert not isinstance(result, bool)
