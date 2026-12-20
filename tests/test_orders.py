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

# test duplicate order ID is rejected (O1)
def test_duplicate_order_id_raises_value_error(shop):
    shop.place('O1', 'A', 1, 2000)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 1, 2000)

# test unknown SKU is rejected (O2)
def test_unknown_sku_raises_value_error(shop):
    with pytest.raises(ValueError):
        shop.place('O1', 'Z', 1, 2000)

# test non-positive quantity is rejected (O3)
@pytest.mark.parametrize("quantity", [0, -1])
def test_non_positive_quantity_raises_value_error(shop, quantity):
    with pytest.raises(ValueError):
        shop.place('O1', 'A', quantity, 2000)

# test non-positive unit price is rejected (O4)
@pytest.mark.parametrize("unit_price", [0, -1])
def test_non_positive_unit_price_raises_value_error(shop, unit_price):
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 1, unit_price)

# test quantity above available stock is rejected (O5)
def test_quantity_above_stock_raises_value_error(shop):
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 6, 2000)

# test invalid order does not change stock or orders (O8)
def test_rejected_order_does_not_change_state(shop):
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 6, 2000)
    assert shop.stock['A'] == 5
    assert shop.orders == {}

# test shipping a PLACED order changes status to SHIPPED (O13)
def test_ship_placed_order_changes_status(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'

# test shipping does not change stock (O13)
def test_ship_does_not_change_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    assert shop.stock['A'] == 3

# test cancelling a PLACED order changes status to CANCELLED (O14)
def test_cancel_placed_order_changes_status(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'

# test cancelling restores reserved stock (O14)
def test_cancel_restores_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    assert shop.stock['A'] == 5

# test shipping an already SHIPPED order is rejected (O16)
def test_ship_shipped_order_raises_error(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    with pytest.raises(ValueError):
        shop.ship('O1')

# test cancelling a SHIPPED order is rejected (O16)
def test_cancel_shipped_order_raises_error(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')

# test shipping a CANCELLED order is rejected (O16)
def test_ship_cancelled_order_raises_error(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    with pytest.raises(ValueError):
        shop.ship('O1')

# test cancelling a CANCELLED order is rejected and stock is restored only once (O14, O16, O17)
def test_cancel_cancelled_order_raises_error_and_keeps_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.stock['A'] == 5

# test shipping an unknown order ID is rejected (O18)
def test_ship_unknown_order_raises_error(shop):
    with pytest.raises(KeyError):
        shop.ship('X1')

# test cancelling an unknown order ID is rejected (O18)
def test_cancel_unknown_order_raises_error(shop):
    with pytest.raises(KeyError):
        shop.cancel('X1')

# test ordering a product with zero stock is rejected (O5)
def test_order_zero_stock_product_raises_error(shop):
    with pytest.raises(ValueError):
        shop.place('O1', 'B', 1, 2000)

# test valid quantity boundaries are accepted (O3, O5)
@pytest.mark.parametrize("quantity, expected_stock", [
    (1, 4),
    (4, 1),
])
def test_valid_quantity_boundaries(shop, quantity, expected_stock):
    shop.place('O1', 'A', quantity, 2000)
    assert shop.stock['A'] == expected_stock

# test invalid transition SHIPPED + ship does not change state or stock (O17)
def test_ship_shipped_order_keeps_state_and_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    with pytest.raises(ValueError):
        shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3

# test invalid transition CANCELLED + ship does not change state or stock (O17)
def test_ship_cancelled_order_keeps_state_and_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    with pytest.raises(ValueError):
        shop.ship('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == 5

# test unknown order ID does not change stock or orders (O18)
def test_ship_unknown_order_keeps_state(shop):
    with pytest.raises(KeyError):
        shop.ship('X1')
    assert shop.stock == {'A': 5, 'B': 0}
    assert shop.orders == {}

# test unknown order ID does not change stock or orders on cancel (O18)
def test_cancel_unknown_order_keeps_state(shop):
    with pytest.raises(KeyError):
        shop.cancel('X1')
    assert shop.stock == {'A': 5, 'B': 0}
    assert shop.orders == {}

# test premium flag is applied to stored total (O10, P2, P6)
def test_order_total_with_premium_flag(shop):
    shop.place('O1', 'A', 2, 2000, premium=True)
    assert shop.orders['O1']['total'] == 4100

# test coupon flag is applied to stored total (O10, P3, P8)
def test_order_total_with_coupon_flag(shop):
    shop.place('O1', 'A', 2, 2000, coupon=True)
    assert shop.orders['O1']['total'] == 4800

# test express flag is applied to stored total (O10, P7)
def test_order_total_with_express_flag(shop):
    shop.place('O1', 'A', 2, 2000, express=True)
    assert shop.orders['O1']['total'] == 5500

# test place returns the calculated total (O10)
def test_place_returns_calculated_total(shop):
    result = shop.place('O1', 'A', 2, 2000)
    assert result == 5000

# test the constructor does not modify the caller's stock dictionary (implementation property)
def test_constructor_copies_initial_stock():
    initial = {'A': 5}
    shop = Bookstore(initial)
    shop.place('O1', 'A', 2, 2000)
    assert initial == {'A': 5}

# test every kind of invalid order leaves stock and orders unchanged (O8)
@pytest.mark.parametrize("order_id, sku, quantity, unit_price", [
    ('O1', 'A', 1, 2000),   # duplicate order ID
    ('O2', 'Z', 1, 2000),   # unknown SKU
    ('O2', 'A', 0, 2000),   # zero quantity
    ('O2', 'A', 1, 0),      # zero unit price
])
def test_invalid_order_does_not_change_state(shop, order_id, sku, quantity, unit_price):
    shop.place('O1', 'A', 1, 2000)       # one valid order first
    with pytest.raises(ValueError):
        shop.place(order_id, sku, quantity, unit_price)
    assert shop.stock == {'A': 4, 'B': 0}
    assert list(shop.orders) == ['O1']

# test invalid transition SHIPPED + cancel does not change state or stock (O17)
def test_cancel_shipped_order_keeps_state_and_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3

# test invalid transition CANCELLED + cancel does not change state or stock (O17)
def test_cancel_cancelled_order_keeps_state_and_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == 5