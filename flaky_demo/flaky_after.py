import pytest
from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    # Isolation: pytest calls this function again for every test,
    # so each test gets its own fresh store and shares nothing.
    return Bookstore({'A': 5})


def test_place_order(shop):
    shop.place('O1', 'A', 2, 2000)
    assert shop.orders['O1']['status'] == 'PLACED'


def test_ship_order(shop):
    # Controlled dependency: the test builds its own precondition.
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'


def test_stock_after_order(shop):
    # Controlled dependency: the test builds its own precondition.
    shop.place('O1', 'A', 2, 2000)
    assert shop.stock['A'] == 3