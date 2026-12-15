import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fare import shipping_fee  # noqa: E402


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
        shipping_fee(1000, w)


@pytest.mark.parametrize("w", [0.5, 1, 10])
def test_light_weight_valid(w):
    assert shipping_fee(1000, w) == 600


def test_max_weight_30_is_valid():
    assert shipping_fee(1000, 30) == 600 + 20 * 100


# S3
def test_free_at_threshold():
    assert shipping_fee(5000, 1) == 0


def test_free_above_threshold():
    assert shipping_fee(10000, 25) == 0


def test_not_free_just_below_threshold():
    assert shipping_fee(4999, 1) == 600


# S5
def test_heavy_rounds_up():
    assert shipping_fee(1000, 10.5) == 700


def test_heavy_integer_excess():
    assert shipping_fee(1000, 11) == 700
    assert shipping_fee(1000, 12) == 800


def test_heavy_fraction_over_integer():
    assert shipping_fee(1000, 11.2) == 800


# S6
def test_remote_surcharge():
    assert shipping_fee(1000, 1, remote=True) == 1400


def test_remote_not_free_at_threshold():
    assert shipping_fee(5000, 1, remote=True) == 1400


def test_remote_heavy():
    assert shipping_fee(1000, 12, remote=True) == 1600


# S7 / S8
def test_member_discount():
    r = shipping_fee(1000, 1, member=True)
    assert r == 540
    assert type(r) is int


def test_member_discount_remote_heavy():
    r = shipping_fee(1000, 12.5, remote=True, member=True)
    assert r == 1530  # (600 + 300 + 800) * 0.9
    assert type(r) is int


def test_member_free_still_zero():
    assert shipping_fee(5000, 1, member=True) == 0


def test_return_type_int():
    assert type(shipping_fee(1000, 1)) is int
    assert type(shipping_fee(1000, 15.5, remote=True)) is int
