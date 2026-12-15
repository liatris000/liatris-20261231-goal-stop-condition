import pytest

from fare import shipping_fee


# S1
def test_negative_subtotal_raises():
    with pytest.raises(ValueError):
        shipping_fee(-1, 1)


def test_zero_subtotal_is_valid():
    assert shipping_fee(0, 1) == 600


# S2
@pytest.mark.parametrize("w", [0, -1, 30.5, 31])
def test_invalid_weight_raises(w):
    with pytest.raises(ValueError):
        shipping_fee(0, w)


@pytest.mark.parametrize("w", [0.5, 1, 5, 10])
def test_light_weight_is_base_fee(w):
    assert shipping_fee(0, w) == 600


def test_weight_30_is_valid():
    assert shipping_fee(0, 30) == 600 + 20 * 100


# S3
def test_free_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_free_above_threshold_even_heavy():
    assert shipping_fee(10000, 30) == 0


def test_not_free_below_threshold():
    assert shipping_fee(4999, 1) == 600


# S5
@pytest.mark.parametrize(
    "w, fee",
    [(10.5, 700), (11, 700), (11.2, 800), (12, 800), (20, 1600)],
)
def test_heavy_surcharge(w, fee):
    assert shipping_fee(0, w) == fee


# S6
def test_remote_surcharge():
    assert shipping_fee(0, 1, remote=True) == 1400


def test_remote_not_free_over_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_and_heavy():
    assert shipping_fee(0, 12, remote=True) == 1600


# S7
def test_member_discount():
    assert shipping_fee(0, 1, member=True) == 540


def test_member_discount_with_remote_and_heavy():
    # (600 + 200 + 800) * 0.9 = 1440
    assert shipping_fee(0, 12, remote=True, member=True) == 1440


def test_member_free_stays_free():
    assert shipping_fee(5000, 1, member=True) == 0


# S8
@pytest.mark.parametrize(
    "args, kwargs",
    [((0, 1), {}), ((0, 1), {"member": True}), ((0, 12), {"remote": True, "member": True}), ((5000, 1), {})],
)
def test_returns_int(args, kwargs):
    assert type(shipping_fee(*args, **kwargs)) is int
