import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_S1_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_S1_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg が 0 以下、または 30 を超えるなら ValueError(30 ちょうどは有効)
@pytest.mark.parametrize("weight", [0, -0.5, 30.01, 31])
def test_S2_invalid_weight_raises(weight):
    with pytest.raises(ValueError):
        shipping_fee(1000, weight)


def test_S2_weight_30_is_valid():
    assert shipping_fee(1000, 30) == 600 + 20 * 100


# S3: subtotal が 5000 以上で離島でなければ送料 0
@pytest.mark.parametrize("subtotal", [5000, 10000])
def test_S3_free_shipping_at_threshold(subtotal):
    assert shipping_fee(subtotal, 25, member=True) == 0


def test_S3_below_threshold_not_free():
    assert shipping_fee(4999, 1) == 600


# S4: 基本料金 600
def test_S4_base_fee():
    assert shipping_fee(1000, 5) == 600


# S5: 10kg 超過分を 1kg 単位で切り上げ、1kg ごとに 100 加算
@pytest.mark.parametrize(
    "weight, expected",
    [(10, 600), (10.1, 700), (11, 700), (11.5, 800), (20, 1600)],
)
def test_S5_heavy_surcharge(weight, expected):
    assert shipping_fee(1000, weight) == expected


# S6: 離島は 800 加算、5000 以上でも無料にならない
def test_S6_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_S6_remote_not_free_over_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_S6_remote_with_heavy():
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


# S7: 会員は S4〜S6 の額の 1 割引、1 円未満切り捨て
@pytest.mark.parametrize(
    "weight, remote, expected",
    [(1, False, 540), (1, True, 1260), (10.5, False, 630), (15, True, 1710)],
)
def test_S7_member_discount(weight, remote, expected):
    assert shipping_fee(1000, weight, remote=remote, member=True) == expected


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((1000, 1), {}),
        ((5000, 1), {}),
        ((1000, 10.5), {}),
        ((1000, 12.3), {"remote": True, "member": True}),
    ],
)
def test_S8_returns_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
