# CR-01 software review record

| Field             | Value                                                                                        |
| ----------------- | -------------------------------------------------------------------------------------------- |
| Change request    | `docs/CR-01.md` (F-01 to F-04)                                                               |
| Item reviewed     | Pull request for branch `feature/status-integrity` (PR number: 13), merged and tagged v1.1.0 |
| Author            | Isobel Pritchard                                                                             |
| Reviewer          | Hannah Tchibinda (independent)                                                               |
| Review date       | 06-12-2026                                                                                   |
| Method            | Checklist-based walkthrough of the diff, held as a video call.                               |
| Approval recorded | 06-12-2026                                                                                   |

## Review timing

The review took place before the merge.

## Checklist (from section 8 of CR-01)

Complete the Outcome and Comments columns from what was actually discussed on the call. Record anything the reviewer questioned, even if it turned out to be fine.

| #   | Check                                                                                     | Where to look                                                                                                                                     | Outcome (Pass / Fail / Query) | Comments |
| --- | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------- | -------- |
| 1   | The code matches sections 3.1 to 3.4 of the CR, with the constants named and not repeated | `src/calculations.py` (`REL_TOL`, `ABS_TOL_KG`, `at_or_above`, `check_results_finite`, `margin_kg`), `src/status.py`                              | PASS                          |          |
| 2   | The decision order and the three outcomes are unchanged                                   | `src/status.py` `assess_status`: Insufficient, then Below, then Meets                                                                             | PASS                          |          |
| 3   | No unrelated changes are in the diff                                                      | `git diff v1.0.0 v1.1.0 --stat`                                                                                                                   | PASS                          |          |
| 4   | Every new branch is exercised by a test                                                   | `tests/test_status.py`, `tests/test_calculations.py`, `tests/test_ui.py`; `evidence/v1.1.0/coverage.txt` (`status.py` and `calculations.py` 100%) | PASS                          |          |
| 5   | Error messages are clear and contain no non-finite figure                                 | `src/ui.py` `show_results`; `evidence/v1.1.0/TC11.3.txt`, `TC11.4.txt`, `TC13.5.txt`                                                              | PASS                          |          |
| 6   | The README states the version and the behaviour change                                    | `README.md`                                                                                                                                       | PASS                          |          |

## Acceptance criteria cross-check

| AC   | Criterion                                                                 | Evidence                                                                                  | Reviewer agrees (Y / N) |
| ---- | ------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | ----------------------- |
| AC-1 | A non-finite endpoint never yields a status                               | TC11.1, TC11.2 PASS; TC13.1 passed in pytest                                              | Y                       |
| AC-2 | No infinite or NaN figure is displayed                                    | TC11.3, TC11.4, TC13.5 PASS                                                               | Y                       |
| AC-3 | Equality at the threshold reports Meets with margin 0.0                   | TC6.10, TC6.11 PASS; TC13.4 passed in pytest                                              | Y                       |
| AC-4 | A real shortfall is still reported; a rounding-size one is not            | TC13.3 and TC13.2 passed in pytest                                                        | Y                       |
| AC-5 | No case that passed at v1.0.0 fails at v1.1.0; all 33 existing tests pass | `evidence/v1.1.0/results.csv` (no PASS to FAIL change); `pytest_existing.txt` (51 passed) | Y                       |
| AC-6 | `status.py` and `calculations.py` keep 100% branch coverage               | `evidence/v1.1.0/coverage.txt`                                                            | Y                       |

## Findings from the review

None raised

## Outcome

Approved, on 06-12-2026, by Hannah Tchibinda.

Residual points noted for the report: RK-12 and RK-13 (tolerance risks, accepted in section 4 of the CR), and the open findings F-05 to F-08 (see `docs/findings_register.md`).
