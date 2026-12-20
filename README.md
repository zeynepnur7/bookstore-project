# Online Bookstore testing project

Software testing term project: test design, defect finding, coverage, mutation testing, CI and a flaky-test demonstration for a small Python bookstore application (`bookstore/pricing.py` and `bookstore/orders.py`).

The authoritative requirements are in the separate student project brief. The implementation was not treated as the specification.

## Requirements

- Python 3.12 is used by the CI workflow. The local runs recorded in `evidence/` used Python 3.13.0 and pytest 8.4.2.
- Run all commands from this directory.

```
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Running the final tests

```
python -m pytest -v
```

Expected result with the corrected application: **82 passed** (2 starter tests, 40 pricing tests, 40 order tests).

Coverage (statement and branch):

```
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

Recorded coverage results are in `evidence/coverage_*.txt` and `evidence/coverage_*.xml`.

## Repository layout

| Path | Content |
|---|---|
| `bookstore/` | Application code (corrected version) |
| `tests/test_starter.py` | Supplied starter tests (unchanged) |
| `tests/test_pricing.py` | Tests for `discount_rate`, `shipping_fee` and `order_total` (P1-P11) |
| `tests/test_orders.py` | Tests for `Bookstore.place`, `ship` and `cancel` (O1-O18) |
| `flaky_demo/` | Separate order-dependent test demonstration (not collected by `python -m pytest`) |
| `evidence/` | Terminal outputs, coverage reports, mutation log and CI screenshots |
| `.github/workflows/tests.yml` | Supplied CI workflow |

## Defects found and corrected

The original implementation is preserved in the first commit (`5559fac`, "Initial baseline commit"). Each correction is a separate commit that changes one line of application code (plus its evidence file).

| ID | Location | Problem | Fix commit |
|---|---|---|---|
| DEF-01 | `pricing.py`, `discount_rate` | Premium customers with a subtotal of exactly 10,000 cents got 10 % instead of 15 % (`>` instead of `>=`) | `b5c7271` |
| DEF-02 | `orders.py`, `place` | Ordering exactly the available stock was rejected (`>=` instead of `>`) | `a9f53d8` |
| DEF-03 | `orders.py`, `cancel` | A SHIPPED order could be cancelled, which changed its status and restored stock | `2148e47` |

To reproduce the failures on the original implementation:

```
git checkout 5559fac -- bookstore/
python -m pytest -q
git checkout HEAD -- bookstore/
```

The failing tests are the four listed in `evidence/run_08_full_suite_original_code.txt`. The last command restores the corrected code. The tag `baseline-corrected` marks the corrected code used as the starting point of the mutation experiment.

## Evidence

| File | Content |
|---|---|
| `evidence/run_01_*` to `run_08_*` | Test runs on the original implementation, as the tests were developed |
| `evidence/run_09_*` to `run_11_*` | Test runs after each defect correction |
| `evidence/run_12_*` | Full final suite (82 tests), including the tests that close the O8 and O17 gaps |
| `evidence/coverage_01_starter_only.*` | Coverage with the starter tests only |
| `evidence/coverage_02_full_suite_original_code.*` | Coverage with the expanded suite on the original implementation |
| `evidence/coverage_03_*` | Coverage of the corrected code with 76 tests |
| `evidence/coverage_04_*` | Coverage of the final suite (82 tests) on the corrected code |
| `evidence/mutation_log.md` | Mutation experiment: table, scores, analysis and reproduction steps |
| `evidence/flaky_00_*` to `flaky_02_*` | Flaky-test demonstration: default order, 10 shuffled runs before and 10 after the repair |
| `evidence/ci_01_*` to `ci_04_*` | CI screenshots: green run, deliberate fault detected, fixed run, coverage artifact |

## Mutation experiment

Mutants are applied by hand, one at a time, and are never committed. The full procedure is in section 8 of `evidence/mutation_log.md`.

## Flaky-test demonstration

`flaky_demo/flaky_before.py` has three tests that share one `Bookstore` object and depend on each other. `flaky_demo/flaky_after.py` is the repaired version (a fixture gives each test a fresh store, and each test builds its own preconditions). The file names do not start with `test_`, so the normal test command and CI do not collect them. The shuffle seed is read from the environment variable `SHUFFLE_SEED` by `flaky_demo/conftest.py`.

```
python -m pytest flaky_demo/flaky_before.py -v                    # default order
SHUFFLE_SEED=3 python -m pytest flaky_demo/flaky_before.py -v     # shuffled order
SHUFFLE_SEED=3 python -m pytest flaky_demo/flaky_after.py -v      # repaired version
```

## Continuous integration

`.github/workflows/tests.yml` runs on every push and pull request. It uses an Ubuntu runner and Python 3.12, installs `requirements.txt`, runs the tests with statement and branch coverage and uploads `coverage.xml` as an artifact. The branch `ci-regression-demo` contains the temporary fault used to show that CI detects a regression. It was never merged into `main`.
