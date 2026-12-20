# Mutation Experiment Log

## 1. Environment and baseline

| Item | Value |
|---|---|
| Python | 3.13.0 (local virtual environment `.venv`) |
| pytest | 8.4.2 |
| Baseline | Git tag `baseline-corrected` (defects DEF-01, DEF-02, DEF-03 fixed) |
| Baseline result | `python -m pytest -q` gives **74 passed** |
| Starter suite | `tests/test_starter.py` (2 tests) |
| Expanded suite, round 1 | all tests in `tests/` at the tag `baseline-corrected` (74 tests) |
| Expanded suite, round 2 | 74 tests plus 2 tests added during round 2 (76 tests, current `main`) |

The code in `bookstore/` is identical in the tag `baseline-corrected` and in the current `main`. Only `tests/` changed after the tag. All line numbers below refer to this code.
After the mutation experiment, six tests were added to close traceability gaps for requirements O8 and O17 (82 tests in total). These tests only add checks and do not change `bookstore/`. A mutant that was killed by a test of the 76-test suite is still killed by the 82-test suite, because that test is still part of it, so the scores in section 5 do not change. The mutants were not run again against the 82-test suite.

## 2. Method

1. Start from the corrected code and a fully passing suite.
2. Apply **one** single-change mutant at a time by hand.
3. Run the expanded suite: `python -m pytest -q`.
4. Run the starter suite on the same mutant: `python -m pytest tests/test_starter.py -q`.
5. Classify the result and restore the baseline with `git restore bookstore/`.
6. Confirm the baseline is clean again before the next mutant.

No mutant was ever committed. No commit after the baseline tag changes `bookstore/`.

Round 1 (M1-M9) used mutants chosen from the requirements and boundary values. Round 2 (M10-M12) used mutants chosen after reading the implementation, to look for behaviour that the tests do not check.

## 3. Mutants

| ID | File:line | Operator type | Original | Mutant | Starter suite | Expanded suite | Tests that kill it |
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
| M10 | `orders.py:20` | Constant | `return total` | `return 0` | Survived | **Survived** with 74 tests, then **Killed** with 76 tests | `test_place_returns_calculated_total` (new) |
| M11 | `pricing.py:6` | Boolean | `if premium:` | `if premium and subtotal < 10000:` | Survived | **Survived** (74 and 76 tests) | **Equivalent** (see 4.1) |
| M12 | `orders.py:5` | Other (aliasing) | `self.stock = dict(stock)` | `self.stock = stock` | Survived | **Survived** with 74 tests, then **Killed** with 76 tests | `test_constructor_copies_initial_stock` (new) |

M7 was a typing mistake (assignment instead of comparison inside an `if`). It is reported as invalid and excluded from the score. M8 repeats the intended change of M7 with correct syntax.

## 4. Analysis of surviving mutants

### 4.1 M11 is equivalent

Line 6 (`if premium:`) is only reached when the condition on line 4 (`premium and subtotal >= 10000`) is false.

- If `premium` is true, the false condition means `subtotal < 10000`. The added condition `subtotal < 10000` is then always true, so the mutant behaves like the original.
- If `premium` is false, both `premium` and `premium and subtotal < 10000` are false.

The mutant returns the same value for every input. No test can kill it, so it is classified as equivalent and excluded from the score.

### 4.2 M10 is a real test gap (killed by a new test)

No test checked the value returned by `place`. The requirements ask for the total to be stored (O10); returning the same total is the behaviour of the supplied implementation. I added `test_place_returns_calculated_total` (expected value 5000 for 2 items at 2000 cents, no flags). With the mutant active, the 74-test suite stayed green and the new test failed (`assert 0 == 5000`).

### 4.3 M12 is non-equivalent but not a stated requirement (killed by a new test)

With the mutant, the store modifies the dictionary that the caller passed in. The requirements do not say that the constructor must copy the stock, so the new test `test_constructor_copies_initial_stock` checks an implementation property rather than a stated requirement. With the mutant active, the 74-test suite stayed green and the new test failed.

## 5. Mutation score

Formula: `mutation score = killed / (killed + non-equivalent survived) x 100`. Equivalent, invalid and timeout mutants are excluded from the score and reported separately.

| Test suite | Killed | Survived (non-equivalent) | Equivalent | Invalid | Timeout | Mutation score |
|---|---|---|---|---|---|---|
| Starter (2 tests) | 0 | 10 | 1 | 1 | 0 | 0 / 10 = **0 %** |
| Expanded, 74 tests (before round 2 tests) | 8 | 2 (M10, M12) | 1 (M11) | 1 (M7) | 0 | 8 / 10 = **80 %** |
| Expanded, 76 tests (final) | 10 | 0 | 1 (M11) | 1 (M7) | 0 | 10 / 10 = **100 %** |

After round 1 alone (M1-M9 against the 74-test suite) the score was 8 / 8 = 100 %.

## 6. Observations

- The starter suite never calls `discount_rate`, `shipping_fee`, `ship` or `cancel`, so it cannot detect any of the 10 non-equivalent mutants.
- M1, M2, M8 and M9 were killed only by boundary-value tests (0 and 15000). Tests that use only far-away values (for example 20000 or 5000) would not have killed them.
- M4 was killed only because the full 8-row discount decision table was tested. Rows with `premium=True` and a large subtotal give the same result for `and` and `or`.
- M6 was killed only by the two tests with a fractional discount (subtotal 9999). Tests with whole-number discounts cannot tell `//` from `/`.
- The score fell from 100 % (round 1) to 80 % (74 tests, after round 2) when the mutants were chosen after reading the implementation. Coverage was already 100 % statement and 100 % branch with the 74-test suite, so coverage did not reveal these two gaps.

## 7. Limitations

- The 11 valid mutants were chosen by hand and cover only a small part of all possible mutants. A score of 100 % on this set does not prove that the suite is complete.
- The tests compare with `==`, so `5000.0 == 5000` is true. Mutant M6 returns a `float`, and the tests would not reject a float result on its own; they only fail because the value is wrong.
- M12 depends on an implementation property that the requirements do not state.

## 8. How to reproduce

1. Clone the repository and activate the virtual environment.
2. For the 74-test results, check out the corrected baseline: `git checkout baseline-corrected`. For the 76-test results, use the current `main`.
3. Run `python -m pytest -q` and confirm `74 passed` (tag) or `76 passed` (`main`).
4. For one row of the table in section 3, open the named file, go to the named line and replace the "Original" expression with the "Mutant" expression. Change nothing else.
5. Run the expanded suite: `python -m pytest -q`.
6. Run the starter suite: `python -m pytest tests/test_starter.py -q`.
7. Record which tests fail and classify the mutant (killed, survived, equivalent, invalid or timeout).
8. Restore the baseline with `git restore bookstore/` and confirm the suite passes again.
9. Repeat from step 4 for the next row.
