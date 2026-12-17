# Mutation Experiment Log

## 1. Environment and baseline

| Item | Value |
|---|---|
| Python | 3.13.0 (local virtual environment `.venv`) |
| pytest | 8.4.2 |
| Baseline | Git tag `baseline-corrected` (all three defects DEF-01, DEF-02, DEF-03 fixed) |
| Baseline result | `python -m pytest -q` gives **74 passed** |
| Starter suite | `tests/test_starter.py` (2 tests) |
| Expanded suite | all tests in `tests/` (74 tests, including the 2 starter tests) |

All line numbers below refer to the code at the tag `baseline-corrected`.

## 2. Method

1. Start from the corrected code and a fully passing suite (tag `baseline-corrected`).
2. Apply **one** single-change mutant at a time by hand.
3. Run the expanded suite: `python -m pytest -q`.
4. Run the starter suite on the same mutant: `python -m pytest tests/test_starter.py -q`.
5. Classify the result and restore the baseline with `git restore bookstore/`.
6. Confirm the baseline is clean again (`74 passed`) before the next mutant.

No mutant was ever committed. `bookstore/` has no mutation in any commit after the baseline tag.

## 3. Mutants

| ID | File:line | Operator type | Original | Mutant | Starter suite | Expanded suite | Tests that kill it (expanded suite) |
|---|---|---|---|---|---|---|---|
| M1 | `pricing.py:2` | Relational | `if subtotal < 0:` | `if subtotal <= 0:` | Survived | **Killed** | `test_zero_subtotal_discount_rate` |
| M2 | `pricing.py:16` | Relational | `if subtotal >= 15000:` | `if subtotal > 15000:` | Survived | **Killed** | 3 x `test_shipping_fee_boundary_values[15000-...]`, `test_order_total_decision_table[15000-True-False-False-12750]` |
| M3 | `orders.py:32` | Arithmetic | `self.stock[order['sku']] += order['quantity']` | `self.stock[order['sku']] -= order['quantity']` | Survived | **Killed** | `test_cancel_restores_stock`, `test_cancel_cancelled_order_raises_error_and_keeps_stock`, `test_ship_cancelled_order_keeps_state_and_stock` |
| M4 | `pricing.py:4` | Boolean | `if premium and subtotal >= 10000:` | `if premium or subtotal >= 10000:` | Survived | **Killed** | 10 tests: 4 x `test_discount_rate_decision_table`, 2 x `test_discount_rate_bounadry_values`, 3 x `test_order_total_decision_table`, `test_order_total_with_premium_flag` |
| M5 | `pricing.py:19` | Constant | `return 500` | `return 600` | Survived | **Killed** | 6 tests: 2 x `test_shipping_fee_decision_table`, `test_shipping_fee_boundary_values[14999-True-False-500]`, 2 x `test_order_total_decision_table`, `test_order_total_with_premium_flag` |
| M6 | `pricing.py:26` | Arithmetic | `subtotal * discount_rate(...) // 100` | `subtotal * discount_rate(...) / 100` | Survived | **Killed** | `test_order_total_decision_table[9999-True-False-False-9500]`, `test_order_total_decision_table[9999-False-True-False-10500]` |
| M7 | `orders.py:12` | Relational (intended) | `quantity <= 0` | `quantity = 0` | n/a | n/a | **Invalid**: `SyntaxError`, no test could run |
| M8 | `orders.py:12` | Relational | `quantity <= 0` | `quantity < 0` | Survived | **Killed** | `test_non_positive_quantity_raises_value_error[0]` |
| M9 | `orders.py:12` | Relational | `unit_price <= 0` | `unit_price < 0` | Survived | **Killed** | `test_non_positive_unit_price_raises_value_error[0]` |

M7 was a typing mistake (assignment instead of comparison inside an `if`). It is reported as invalid and excluded from the score. M8 repeats the intended change of M7 with correct syntax.

## 4. Summary and mutation score

Formula: `mutation score = killed / (killed + non-equivalent survived) x 100`. Invalid, equivalent and timeout mutants are excluded from the score and reported separately.

| Test suite | Killed | Survived (non-equivalent) | Equivalent | Invalid | Timeout | Mutation score |
|---|---|---|---|---|---|---|
| Starter (2 tests) | 0 | 8 | 0 | 1 | 0 | 0 / 8 = **0 %** |
| Expanded (74 tests) | 8 | 0 | 0 | 1 | 0 | 8 / 8 = **100 %** |

## 5. Observations

- The starter suite never calls `discount_rate`, `shipping_fee`, `ship` or `cancel`, so it cannot detect any of the 8 valid mutants.
- M1, M2, M8 and M9 were killed only by boundary-value tests (0, 15000). A test using only far-away values (for example 20000 or 5000) would not have killed them.
- M4 was killed only because the full 8-row discount decision table was tested. Rows with `premium=True` and a large subtotal give the same result for `and` and `or`.
- M6 was killed only by the two tests with a fractional discount (subtotal 9999). Tests with whole-number discounts cannot tell `//` from `/`.
- The tests compare with `==`, so `5000.0 == 5000` is true. Mutant M6 therefore returns a `float` that the tests do not reject by type.

## 6. Limitations

- The 8 valid mutants were chosen by hand and cover only a small part of all possible mutants. A score of 100 % on this set does not prove the suite is complete.
- No equivalent-mutant analysis was needed, because no valid mutant survived.
- Additional mutants targeting less-tested code are planned (see section 8).

## 7. How to reproduce

1. Clone the repository and activate the virtual environment.
2. Check out the corrected baseline: `git checkout baseline-corrected`.
3. Run `python -m pytest -q` and confirm `74 passed`.
4. For one row of the table in section 3, open the named file, go to the named line and replace the "Original" expression with the "Mutant" expression. Change nothing else.
5. Run the expanded suite: `python -m pytest -q`.
6. Run the starter suite: `python -m pytest tests/test_starter.py -q`.
7. Record which tests fail and classify the mutant (killed, survived, equivalent, invalid or timeout).
8. Restore the baseline with `git restore bookstore/` and confirm `74 passed` again.
9. Repeat from step 4 for the next row.

## 8. Second round (to be completed)

| ID | File:line | Original | Mutant | Starter suite | Expanded suite | Class |
|---|---|---|---|---|---|---|
| | | | | | | |
