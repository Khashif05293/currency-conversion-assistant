# Currency Conversion Assistant – Test Results

## 1. Project Information

| Attribute | Details |
|---|---|
| Project | Currency Conversion Assistant |
| Group | Group 25 |
| Course | Conversational AI |
| Testing responsibility | Member 4 |
| Testing framework | Pytest |
| Development environment | Google Colab |
| Testing date | 8 December 2026 |

## 2. Testing Objectives

The testing process was designed to verify:

- Correct currency conversion calculations.
- Input validation and normalization.
- Supported and unsupported currency handling.
- Ambiguous currency clarification.
- Missing information detection.
- Multi-turn conversational context retention.
- Session isolation.
- Date-specific exchange rate retrieval.
- JSON response contract compliance.
- Integration between project modules.
- Preservation of existing team functionality.

## 3. Testing Environment

| Component | Version or description |
|---|---|
| Python | 3.13.18 |
| Pytest | 9.2.0 |
| Operating system | Linux |
| Architecture | x86_64 |
| Execution platform | Google Colab |
| Exchange rate source | Local sample CSV dataset |
| Dataset | data/exchange_rates.csv |
| Available rate dates | 2026-12-01 and 2026-12-02 |

The application uses dated sample exchange rates
rather than live financial market exchange rates.

## 4. Testing Methodology

The following testing approaches were applied:

### 4.1 Functional Verification

Representative conversational requests were
executed through the application controller.

### 4.2 Unit Testing

Individual validation, clarification and response
generation functions were tested independently.

### 4.3 Integration Testing

Interactions between conversation management,
state management, currency conversion, validation,
clarification and response generation were tested.

### 4.4 Regression Testing

The complete existing and newly implemented
automated test suite was executed together.

## 5. Functional Verification Results

| ID | Test scenario | Expected status | Actual status | Result |
|---|---|---|---|---|
| F01 | Convert 100 USD to INR | success | success | PASS |
| F02 | Convert 100 USD | clarification | clarification | PASS |
| F03 | INR follow-up | success | success | PASS |
| F04 | Convert 100 dollars to INR | clarification | clarification | PASS |
| F05 | AUD clarification follow-up | success | success | PASS |
| F06 | Convert 100 XYZ to INR | error | error | PASS |
| F07 | Convert -100 USD to INR | error | error | PASS |

Final functional verification:

- Total scenarios: 7
- Passed: 7
- Failed: 0
- Pass rate: 100%
- JSON contract compliance: 100%

## 6. Existing Team Automated Tests

| Test module | Passed | Failed |
|---|---:|---:|
| test_conversation.py | 14 | 0 |
| test_currency_engine.py | 12 | 0 |
| Total | 26 | 0 |

All existing team tests passed after integration.

Execution time: 0.10 seconds.

Pytest exit code: 0.

The existing team test files were preserved.

## 7. Module 4 Unit Test Results

Test file: tests/test_validation.py

| Test category | Passed | Failed |
|---|---:|---:|
| Amount validation and normalization | 15 | 0 |
| Currency validation | 11 | 0 |
| Currency name resolution | 7 | 0 |
| Missing information and clarification | 4 | 0 |
| Complete conversion request validation | 4 | 0 |
| JSON response contract | 3 | 0 |
| Conversion response generation | 1 | 0 |
| Total | 45 | 0 |

Pass rate: 100%.

Execution time: 0.10 seconds.

Pytest exit code: 0.

## 8. Automated Integration Test Results

Test file: tests/test_integration.py

| ID | Test scenario | Result |
|---|---|---|
| I01 | Standard currency conversion | PASS |
| I02 | Missing target currency and follow-up | PASS |
| I03 | Ambiguous currency and follow-up | PASS |
| I04 | Unsupported currency | PASS |
| I05 | Negative amount | PASS |
| I06 | Zero amount | PASS |
| I07 | Cross-currency conversion | PASS |
| I08 | Same-currency conversion | PASS |
| I09 | Explicit exchange rate date | PASS |
| I10 | Unavailable exchange rate date | PASS |
| I11 | Conversational context retention | PASS |
| I12 | Session isolation | PASS |
| I13 | AED currency conversion | PASS |
| I14 | Empty input handling | PASS |
| I15 | Success response JSON contract | PASS |
| I16 | Clarification response JSON contract | PASS |
| I17 | Error response JSON contract | PASS |

Total integration tests: 17.

Passed: 17.

Failed: 0.

Pass rate: 100%.

Execution time: 0.10 seconds.

Pytest exit code: 0.

## 9. Complete Regression Test Results

| Test module | Total | Passed | Failed |
|---|---:|---:|---:|
| test_conversation.py | 14 | 14 | 0 |
| test_currency_engine.py | 12 | 12 | 0 |
| test_validation.py | 45 | 45 | 0 |
| test_integration.py | 17 | 17 | 0 |
| Total | 88 | 88 | 0 |

### Final Execution Summary

- Total automated tests: 88
- Passed: 88
- Failed: 0
- Pass rate: 100%
- Execution time: 0.24 seconds
- Pytest exit code: 0

Actual Pytest execution summary:

```text
============================== 88 passed in 0.24s ==============================
```


## 10. Defect Identification and Resolution

### Defect D01 - Negative Amount Handling

Initial input:

    Convert -100 USD to INR

Expected behaviour:

    Return an INVALID_AMOUNT error.

Initial observed behaviour:

    Return a clarification requesting the amount.

### Root Cause

The conversation follow-up parser did not extract
the negative amount. Consequently, missing amount
information was passed to the validation module.

### Corrective Action

The application controller was updated to reuse
the existing non-positive amount detection function
before conversation parameter extraction.

Module 4 now generates a structured INVALID_AMOUNT
error response for negative and zero amounts.

### Final Verification

- Negative amount handling: PASS
- Zero amount handling: PASS
- Functional verification: 7/7 passed
- Complete regression testing: 88/88 passed

Status: Resolved in the integrated working copy.

## 11. JSON Response Contract Verification

The agreed JSON response structure contains four
top-level fields:

    {
        "status": "success",
        "message": "Conversion result",
        "data": {},
        "error": null
    }

Supported response statuses:

- success
- clarification
- error

Verification covered:

- Required response fields.
- Valid response status values.
- Data and error field consistency.
- JSON serialization.
- Successful conversion responses.
- Clarification responses.
- Error responses.

All implemented JSON contract tests passed.

## 12. Individual Contribution - Member 4

Responsibilities completed:

- Amount validation and normalization.
- Dataset-based currency validation.
- Currency alias resolution.
- Ambiguous currency clarification.
- Missing information detection.
- Structured error response generation.
- Structured conversion response generation.
- JSON response contract verification.
- Cross-module integration support.
- Automated unit test implementation.
- Automated integration test implementation.
- Regression testing.
- Test results documentation.

### Automated Testing Contribution

| Contribution | Test count |
|---|---:|
| Newly implemented unit tests | 45 |
| Newly implemented integration tests | 17 |
| Total newly implemented tests | 62 |
| Existing team tests preserved | 26 |
| Complete project test suite | 88 |

Member 4 implemented 62 of the 88 automated test
cases, representing 70.45% of the current
automated test suite.

This percentage represents test case contribution,
not overall project contribution.

## 13. Test Execution Instructions

Execute the following commands from the project
root directory.

### Validation Tests

    python -m pytest tests/test_validation.py -v

### Integration Tests

    python -m pytest tests/test_integration.py -v

### Complete Regression Test Suite

    python -m pytest tests -v --tb=short

## 14. Testing Limitations and Pending Verification

- Exchange rates are based on a fixed sample dataset.
- Live exchange rate retrieval is not tested.
- Streamlit interface testing remains pending.
- Multi-word currency names were verified at unit
  level but require additional end-to-end testing.
- Controller-level reset handling requires
  additional verification.
- Additional malformed and unrecognized
  conversational inputs require verification.
- Proposed changes to other team members' modules
  require team review before merging.
- Passing the implemented tests does not guarantee
  correctness for every possible user input.

## 15. Conclusion

The integrated Currency Conversion Assistant
successfully passed all 88 automated tests.

The final regression test execution achieved a
100% pass rate with zero observed test failures.

The results demonstrate successful validation,
clarification, response generation, currency
conversion and conversational integration for
the implemented test scenarios.

The existing team automated tests were preserved
and passed alongside the newly implemented tests.

Further interface verification and team review
are required before final project submission.

## 16. Final Integration Verification

### Resolved Defects

- D01: Negative amount handling.
- D02: Multi-word currency recognition.
- D03: Malformed amount handling.
- D04: Non-numeric amount handling.

### Additional Functional Verification

- Multi-word currency verification: 5/5 passed.
- Amount validation verification: 10/10 passed.
- JSON contract compliance: All 15 targeted checks passed.

### Final Automated Regression Results

    ============================== 88 passed in 0.18s ==============================

Pytest exit code: 0.

### Outstanding Team Integration Items

- D05: Improve invalid date error messages.
- D06: Prevent stale conversions for unrecognized messages.
- D07: Correct conversation reset handling.
- Streamlit interface availability and verification.
- Project dependency configuration.
- Team review of proposed controller and parser changes.

Module 4 implementation and testing are complete
for the verified scope.

Outstanding team integration items remain pending
and are not represented as resolved.
