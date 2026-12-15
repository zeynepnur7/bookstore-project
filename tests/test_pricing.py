import pytest
from bookstore.pricing import shipping_fee, discount_rate, order_total


# ---P1 negative/zero subtotal for discount_rate and shipping_fee functions
def test_negative_subtotal_discount_rate():
    with pytest.raises(ValueError):
        discount_rate(-1, False, False)

def test_negative_subtotal_shipping_fee():
    with pytest.raises(ValueError):
        shipping_fee(-1, False, False)

def test_zero_subtotal_discount_rate():
    assert discount_rate(0, False, False) == 0

def test_zero_subtotal_shipping_fee():
    assert shipping_fee(0, False, False) == 1000


# ---- P2, P3, P4: discount decision table (full table, 8 rows) ----
#parametrize tests
@pytest.mark.parametrize("subtotal, premium, coupon,expected",[
    (20000,True,True,15),
    (20000,True,False,15),
    (20000,False,True,5),
    (20000,False,False,0),
    (5000,True,True,10),
    (5000,True,False,10),
    (5000,False,True,5),
    (5000,False,False,0),
])
def test_discount_rate_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected

#boundary values for discount rate
@pytest.mark.parametrize("subtotal, premium, coupon,expected",[
    (9999,True,False,10),
    (10000,True,False,15),
    (10001,True,False,15),
    (9999, True, True, 10),
    (10000, True, True, 15),
    (10001, True, True, 15),
])
def test_discount_rate_bounadry_values(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# ---- P5, P6, P7, P8: shipping fee decision table (full table, 8 rows) ----
#parametrize tests
@pytest.mark.parametrize("subtotal, premium, express ,expected",[
    (20000,True,True,0),
    (20000,True,False,0),
    (20000,False,True,0),
    (20000,False,False,0),
    (5000,True,True,500),
    (5000,True,False,500),
    (5000,False,True,1500),
    (5000,False,False,1000),
])
def test_shipping_fee_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected

#boundary values for shipping fee
@pytest.mark.parametrize("subtotal, premium, express,expected",[
    (14999,False,False,1000),
    (15000,False,False,0),
    (15001,False,False,0),
    (14999, True, False, 500),
    (15000, True, False, 0),
    (15001, True, False, 0),
    (14999, False, True, 1500),
    (15000, False, True, 0),
    (15001, False, True, 0),
])
def test_shipping_fee_boundary_values(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# ---- P9, P10, P11: order total  ----
#parametrize tests
@pytest.mark.parametrize("subtotal, premium, coupon, express ,expected",[
    (20000,False,False,False,20000),
    (8000,True,False,False,7700),
    (9999,True,False,False,9500),
    (9999,False,True,False,10500),
    (15000,True, False,False,12750),
])
def test_order_total_decision_table(subtotal, premium, coupon, express ,expected):
    assert order_total(subtotal, premium, coupon, express) == expected