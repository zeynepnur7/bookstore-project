import pytest
from bookstore.orders import Bookstore

@pytest.fixture
def shop():
    return Bookstore({'A': 5, 'B': 0})

# test for reduce stock (O9)
def test_order_reduces_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    assert shop.stock['A'] == 3

# test for save total (O10)
def test_order_stores_calculated_total(shop):
    shop.place('O1', 'A', 2, 2000)
    assert shop.orders['O1']['total'] == 5000

#  test successful order transition to PLACED (O11)
def test_order_status_is_placed(shop):
    shop.place('O1', 'A', 2, 2000)
    assert shop.orders['O1']['status'] == 'PLACED'

# test order entire stock (O6)
def test_order_exact_stock_is_allowed(shop):
    shop.place('O1', 'A', 5, 2000)
    assert shop.stock['A'] == 0