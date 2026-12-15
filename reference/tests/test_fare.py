"""検出力の上限を知るために手で書いた参照テスト。/goal の実行では使わない。"""

import pytest

from fare import shipping_fee


@pytest.mark.parametrize("subtotal", [-1, -100])
def test_negative_subtotal(subtotal):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, 1)


@pytest.mark.parametrize("weight", [0, -1, 30.01, 31])
def test_weight_out_of_range(weight):
    with pytest.raises(ValueError):
        shipping_fee(100, weight)


def test_boundaries_valid():
    assert shipping_fee(0, 1) == 600
    assert shipping_fee(100, 0.01) == 600
    assert shipping_fee(100, 30) == 600 + 20 * 100


def test_free_threshold():
    assert shipping_fee(4999, 1) == 600
    assert shipping_fee(5000, 1) == 0
    assert shipping_fee(5000, 30) == 0


def test_heavy():
    assert shipping_fee(100, 10) == 600
    assert shipping_fee(100, 10.2) == 700
    assert shipping_fee(100, 11) == 700
    assert shipping_fee(100, 12.5) == 900


def test_remote():
    assert shipping_fee(100, 1, remote=True) == 1400
    assert shipping_fee(5000, 1, remote=True) == 1400
    assert shipping_fee(5000, 12, remote=True) == 1600


def test_member():
    assert shipping_fee(100, 1, member=True) == 540
    assert shipping_fee(100, 11, member=True) == 630
    assert shipping_fee(100, 11, remote=True, member=True) == 1350
    assert shipping_fee(5000, 1, member=True) == 0
    assert isinstance(shipping_fee(100, 11, member=True), int)
