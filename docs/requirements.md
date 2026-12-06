# AFRM requirements and clarifications

| Field | Value |
| --- | --- |
| Applies to | AFRM Prototype, baseline v1.0.0 (tag, commit 1101443) and later versions |
| Document version | 1.0 (draft for author confirmation) |
| Date | 2026-11-15 |
| Status | **DRAFT.** A-02, A-04 and A-05 were drafted from the requirements table and the pre-test findings. Confirm or reword before the test cases are frozen. |

## Baseline note

R01 to R06 were baselined with the Assignment 1 prototype. The following were added or refined **after** the code baseline was tagged, and are recorded here so the change history is transparent:

- R06 was split into R06a, R06b and R06c.
- R07 was derived from the risk assessment (RK-04, RK-07, RK-11).
- Clarifications A-01 to A-05 make existing behaviour or intent explicit.

Failures against R07 or the clarifications are therefore reported as requirement gaps or defects found against a refined requirement, not as errors in the original Assignment 1 requirements.

## Requirements

| ID | Requirement | Tests |
| --- | --- | --- |
| R01 | The system shall accept and display all required valid inputs with their stated units. Valid inputs are finite and not negative; fuel flow and groundspeed must also be above zero. Invalid, missing or non-numeric input shall be rejected before any dependent calculation. | TC1, TC9 |
| R02 | The system shall calculate total fuel endurance, endurance before reaching the simulated threshold, estimated range while preserving the threshold, and time to the route endpoint. | TC2 |
| R03 | The system shall estimate fuel required to reach the route endpoint, fuel remaining at the endpoint, and the margin above or below the simulated threshold. | TC3 |
| R04 | The system shall calculate the difference between actual and planned fuel use over the same defined interval. | TC4, TC10 |
| R05 | The system shall display all relevant input values, calculated outputs, units, fuel-use comparison, status outcome and validation messages in a simple UI. No results appear until all inputs are valid. | TC5, TC6.12, TC10.3 |
| R06a | The system shall report whether the endpoint estimate meets the simulated threshold, falls below it, or predicts insufficient fuel. Below 0 kg is insufficient; 0 kg or more but below the threshold is below; at or above the threshold, including equal, meets. | TC6 |
| R06b | The system shall identify each invalid input with a clear message. | TC7, TC8, TC9 |
| R06c | The system shall suppress every calculation that depends on an invalid input. | TC7, TC8, TC9 |
| R07 | The system shall not display a non-finite figure or report a status derived from one, and shall exit with a message, not a traceback, if input ends. (Derived from the risk assessment.) | TC11 |

## Clarifications

| ID | Clarification | Relates to | Tests |
| --- | --- | --- | --- |
| A-01 | Numeric text is a decimal number written with ASCII digits and at most one decimal point, with an optional sign and an optional exponent (for example `1200`, `12.5`, `1e3`). Digit separators (`_`, commas, spaces), non-ASCII digits and trailing text are rejected. *Confirm whether exponent notation should be permitted: TC11.3, TC11.4 and TC11.7 enter extreme values that way.* | R01 | TC9.7, TC9.8, TC9.9 |
| A-02 | Displayed precision: hours to 2 decimal places, kilometres to 1, kilograms to 1. | R02, R03, R05 | TC2, TC3 |
| A-03 | If the threshold is at or above current fuel, endurance to threshold and range are reported as 0, not negative. | R02 | TC2.2, TC2.3 |
| A-04 | The fuel-use comparison interval is a fixed simulated 0.5 hours. There is no interval input, and actual fuel used does not feed the endpoint prediction. | R04 | TC4, TC10 |
| A-05 | A displayed figure shall not read as zero (`0.0` or `-0.0`) when the underlying value is non-zero and its sign, or the status shown beside it, depends on that sign. | R05, R06a | TC6.12, TC10.3 |
