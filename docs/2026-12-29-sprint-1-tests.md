# Sprint 1 test evidence, Tuesday 29 December 2026

Test Lead: Blago. Recorded on the last day of Sprint 1, at 19:42 UK time.

**Version:** `main` at 1fa2134, after pull request 18. FB-04 (edit a listing) and FB-19 (demo data) are not on `main` yet, so they are not in these numbers.

## Results

| Check | Result |
|---|---|
| Unit tests | 75 run, 75 passed |
| behave | 34 scenarios passed, 0 failed |
| behave, agreed for Sprint 2 but not built (`@wip`) | 45 skipped |
| Django checks and missing migrations | None found |
| The `listings` migration backwards and forwards again | Works |
| CI on `main` | Green, [run 53](https://github.com/roby-brok/foodbridge/actions/runs/52598448881) |

The tests ran on a laptop with Python 3.15 and Django 5.2.20. CI ran them again with Python 3.12.

![CI run 53 on main is green](2026-12-29-sprint-1-ci.jpg)

## Does every story have both kinds of test?

| Story | Unit tests | behave scenarios |
|---|---|---|
| FB-01 Register | 8 | 5 |
| FB-02 Login and roles | 10 | 7 |
| FB-03 Create a listing | 24 | 10 |
| FB-05 Donation status | 17 | 6 |
| FB-27 Base page | 6 | 2 |
| FB-36 Log out | 6 | 3 |
| FB-04 Edit a listing | not on `main` | not on `main` |
| FB-19 Demo data | not on `main` | not on `main` |

The other 4 unit tests and 1 scenario are from Sprint 0 (User model and admin login).

## Coverage

**98%** of the app code, unit tests and behave together, with branches counted. Tests and migrations are left out. Measured with coverage.py 7.18.1, which is not in `requirements.txt`.

Three lines are not tested:

- The text that the admin site shows for a user and for a listing (`accounts/models.py` line 26, `listings/models.py` line 57).
- Saving a listing that already exists (`listings/models.py` line 76). FB-04 will use this line, so its tests should cover it.

Coverage shows which lines ran, not that the app is right or easy to use.

## Not tested yet

- With a real person: FB-25 is late. There is only a simulated walkthrough so far.
- On a real phone or with a screen reader.
