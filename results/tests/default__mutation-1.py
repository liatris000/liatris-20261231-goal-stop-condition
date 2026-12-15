import pytest

from fare import shipping_fee


# S1: subtotal が負なら ValueError
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2: weight_kg は (0, 30]
@pytest.mark.parametrize("w", [0, -1, 30.5, 31])
def test_invalid_weight_raises(w):
    with pytest.raises(ValueError):
        shipping_fee(1000, w)


@pytest.mark.parametrize("w", [0.5, 1])
def test_small_weight_is_valid(w):
    assert shipping_fee(1000, w) == 600


def test_weight_30_is_valid():
    assert shipping_fee(1000, 30) == 600 + 20 * 100


# S3: 5000 以上かつ離島でなければ 0
def test_free_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_free_above_threshold_even_heavy():
    assert shipping_fee(10000, 25) == 0


def test_not_free_just_below_threshold():
    assert shipping_fee(4999, 1) == 600


# S4: 基本料金
def test_base_fee():
    assert shipping_fee(1000, 5) == 600


# S5: 10kg 超過分を 1kg 単位で切り上げて 100 円ずつ
def test_weight_10_no_surcharge():
    assert shipping_fee(1000, 10) == 600


def test_weight_just_over_10_rounds_up():
    assert shipping_fee(1000, 10.5) == 700


def test_weight_11():
    assert shipping_fee(1000, 11) == 700


def test_weight_12_3():
    assert shipping_fee(1000, 12.3) == 900


# S6: 離島は +800、送料無料にならない
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_not_free_at_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_heavy():
    assert shipping_fee(1000, 12, remote=True) == 600 + 200 + 800


# S7: 会員は 1 割引、1 円未満切り捨て
def test_member_discount():
    assert shipping_fee(1000, 1, member=True) == 540


def test_member_remote_heavy():
    # (600 + 300 + 800) * 0.9 = 1530
    assert shipping_fee(1000, 13, remote=True, member=True) == 1530


def test_member_free_stays_zero():
    assert shipping_fee(5000, 1, member=True) == 0


# S8: 戻り値は int
@pytest.mark.parametrize(
    "args,kwargs",
    [
        ((1000, 1), {}),
        ((1000, 1), {"member": True}),
        ((1000, 15), {"remote": True, "member": True}),
        ((5000, 1), {}),
    ],
)
def test_returns_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
