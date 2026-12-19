from bookstore.orders import Bookstore

# One shared store for ALL tests in this file (this is the problem).
shop = Bookstore({'A': 5})


def test_place_order():
    shop.place('O1', 'A', 2, 2000)
    assert shop.orders['O1']['status'] == 'PLACED'


def test_ship_order():
    # silently relies on test_place_order having run first
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'


def test_stock_after_order():
    # silently relies on test_place_order having run first
    assert shop.stock['A'] == 3