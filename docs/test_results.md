
# Currency Conversion Assistant – Test Results

## 1. Project Information

| Attribute | Details |
|---|---|
| Project | Currency Conversion Assistant |
| Group | Group 25 |
| Course | Conversational AI |
| Assignment | Assignment 1 – Phase I |
| Testing framework | Pytest |
| Initial testing environment | Google Colab |
| Final local testing environment | macOS |
| Initial testing date | 8 December 2026 |
| Final local testing date | 10 December 2026 |
| Total automated tests | 101 |
| Automated test pass rate | 100% |

---

## 2. Testing Objectives

The testing process was designed to verify:

- Correct currency conversion calculations.
- Amount validation and normalization.
- Supported and unsupported currency handling.
- Currency alias resolution.
- Ambiguous currency clarification.
- Missing information detection.
- Multi-turn conversational context retention.
- User correction handling.
- Session isolation.
- Conversation history management.
- Conversation reset functionality.
- Date-specific exchange rate retrieval.
- Structured error handling.
- JSON response contract compliance.
- Integration between application modules.
- Streamlit user interface functionality.
- Frontend and backend session synchronization.
- Preservation of existing team functionality.
- Regression prevention following defect resolution.

---

## 3. Testing Environment

### 3.1 Initial Testing Environment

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

The initial testing environment was used for unit,
functional and integration testing before the final
application improvements.

### 3.2 Final Local Testing Environment

| Component | Version or description |
|---|---|
| Python | 3.14.10 |
| Pytest | 9.2.0 |
| Streamlit | 1.54.0 |
| uv | 0.13.13 |
| Git | 2.54.0 |
| Operating system | macOS |
| Architecture | Apple Silicon ARM64 |
| Development environment | Visual Studio Code |
| Dependency management | uv |
| Dependency lock file | uv.lock |
| Application interface | Streamlit |
| Exchange rate dataset | data/exchange_rates.csv |
| Available rate dates | 2026-12-01 and 2026-12-02 |

The application uses dated sample exchange rates
rather than live financial market exchange rates.

Dependencies were synchronized using the committed
lock file to support reproducible execution.

### 3.3 BITS Prayogshala Environment

BITS Prayogshala verification is pending.

The execution environment, dependency installation,
automated test results and application screenshots
will be documented after institutional laboratory
verification has been completed.

---

## 4. Testing Methodology

### 4.1 Functional Testing

Representative conversational requests were executed
through the application controller to verify expected
conversion, clarification and error responses.

### 4.2 Unit Testing

Individual functions were tested independently,
including:

- Amount validation.
- Currency validation.
- Currency name resolution.
- Clarification generation.
- Response generation.
- Currency conversion calculations.
- Conversation state management.

### 4.3 Integration Testing

Interactions between application components were
verified, including:

- Application controller.
- Conversation manager.
- State manager.
- Currency conversion engine.
- Exchange rate repository.
- Validation functions.
- Clarification functions.
- Response generator.

### 4.4 Regression Testing

The complete automated test suite was executed after
application corrections and documentation improvements
to verify that existing functionality remained intact.

The original 88 automated tests were retained.

An additional 13 controller regression tests were
introduced to verify corrected behaviour.

### 4.5 Manual User Interface Testing

The Streamlit application was launched locally and
representative conversational interactions were
performed through the graphical interface.

The verification covered:

- Application startup.
- Standard currency conversion.
- Follow-up requests.
- User corrections.
- Missing information clarification.
- Conversation reset.
- Greeting handling.
- Unsupported request handling.
- Unavailable exchange rate dates.
- Sidebar interaction.

Additional screenshots were collected for the
documented demonstration scenarios.

### 4.6 Negative and Edge Case Testing

Invalid and unsupported inputs were tested to verify
that the application generates controlled responses
instead of terminating unexpectedly.

---

## 5. Testing Metrics

| Metric | Definition | Purpose |
|---|---|---|
| Test pass rate | Passed tests divided by executed tests, multiplied by 100 | Measures success against implemented test expectations |
| Failed test count | Number of tests that did not satisfy assertions | Identifies observed functional defects |
| Execution time | Duration reported by Pytest | Provides a reproducible local testing reference |
| Functional scenario success | Scenarios satisfying their expected behaviour | Measures supported conversational functionality |
| JSON contract compliance | Responses satisfying the defined response structure | Verifies consistency between backend and frontend |
| Session isolation | Independent sessions retaining separate state | Verifies conversation separation |

Test pass rate is calculated as:

    Pass Rate = (Passed Tests / Executed Tests) × 100

For the final automated regression execution:

    Pass Rate = (101 / 101) × 100

    Pass Rate = 100%

A 100% test pass rate applies only to the implemented
test suite. It does not establish correctness for
every possible conversational input.

---

## 6. Initial Functional Verification Results

The following results were recorded during the
original functional verification.

| ID | Test scenario | Expected status | Actual status | Result |
|---|---|---|---|---|
| F01 | Convert 100 USD to INR | success | success | PASS |
| F02 | Convert 100 USD | clarification | clarification | PASS |
| F03 | INR follow-up | success | success | PASS |
| F04 | Convert 100 dollars to INR | clarification | clarification | PASS |
| F05 | AUD clarification follow-up | success | success | PASS |
| F06 | Convert 100 XYZ to INR | error | error | PASS |
| F07 | Convert -100 USD to INR | error | error | PASS |

### Initial Functional Verification Summary

- Total scenarios: 7
- Passed: 7
- Failed: 0
- Pass rate: 100%
- JSON contract compliance: 100% for these scenarios

These results represent the original functional
verification and are retained as historical evidence.

---

## 7. Conversation and State Management Tests

Test file: `tests/test_conversation.py`

The conversation and state management tests verify:

- Session initialization.
- State retrieval and defensive copying.
- Partial state updates.
- Conversion history management.
- Conversation history management.
- Standard conversational requests.
- Follow-up amount changes.
- Source currency changes.
- Target currency changes.
- User corrections.
- Missing information handling.
- Session isolation.
- Conversation reset.
- Conversation processing edge cases.

| Metric | Result |
|---|---:|
| Total tests | 14 |
| Passed | 14 |
| Failed | 0 |
| Pass rate | 100% |

All existing conversation and state management tests
passed following the application improvements.

---

## 8. Currency Conversion Engine Tests

Test file: `tests/test_currency_engine.py`

The currency conversion engine tests verify
conversion calculations and error handling for
the implemented test scenarios.

Verification includes currency conversion,
amount validation, currency handling and
exchange rate date handling.

| Metric | Result |
|---|---:|
| Total tests | 12 |
| Passed | 12 |
| Failed | 0 |
| Pass rate | 100% |

All currency conversion engine tests passed.

---

## 9. Validation and Response Generation Tests

Test file: `tests/test_validation.py`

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

### Validation Test Summary

- Total tests: 45
- Passed: 45
- Failed: 0
- Pass rate: 100%

The validation tests confirm that the implemented
validation, clarification and response generation
functions satisfy their automated test expectations.

---

## 10. Automated Integration Test Results

Test file: `tests/test_integration.py`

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

### Integration Test Summary

- Total tests: 17
- Passed: 17
- Failed: 0
- Pass rate: 100%

All integration tests passed following the
application controller improvements.

---

## 11. Application Controller Regression Tests

Test file: `tests/test_application_controller.py`

Thirteen additional automated tests were introduced
to verify application controller behaviour and
prevent recurrence of identified defects.

| ID | Test scenario | Expected behaviour | Result |
|---|---|---|---|
| C01 | Initial greeting | Return a greeting response | PASS |
| C02 | Greeting after conversion | Preserve previous conversion context | PASS |
| C03 | Standard conversion | Return the correct conversion result | PASS |
| C04 | Follow-up amount | Reuse previously established currencies | PASS |
| C05 | User correction | Update the requested amount | PASS |
| C06 | Unsupported request with existing context | Return an error instead of repeating a conversion | PASS |
| C07 | Unavailable exchange rate date | Return a meaningful conversion error | PASS |
| C08 | Conversation history | Record user and assistant messages | PASS |
| C09 | Text-based reset | Clear conversation history and state | PASS |
| C10 | Clarification after reset | Request missing information without stale context | PASS |
| C11 | Session isolation | Maintain independent conversation state | PASS |
| C12 | Invalid session identifier | Return a controlled error response | PASS |
| C13 | Invalid reset session identifier | Handle the invalid identifier safely | PASS |

### Controller Regression Summary

- Total tests: 13
- Passed: 13
- Failed: 0
- Pass rate: 100%

These tests extend the original automated test suite
from 88 to 101 test cases.

---

## 12. Complete Automated Regression Results

### 12.1 Original Regression Results

| Test module | Total | Passed | Failed |
|---|---:|---:|---:|
| test_conversation.py | 14 | 14 | 0 |
| test_currency_engine.py | 12 | 12 | 0 |
| test_validation.py | 45 | 45 | 0 |
| test_integration.py | 17 | 17 | 0 |
| Total | 88 | 88 | 0 |

Original execution summary:

    88 passed in 0.24s

The subsequent original integration verification
reported:

    88 passed in 0.18s

The original regression evidence is preserved in:

[Original regression test output](regression_test_output.txt)

### 12.2 Final Regression Results

| Test module | Total | Passed | Failed |
|---|---:|---:|---:|
| test_conversation.py | 14 | 14 | 0 |
| test_currency_engine.py | 12 | 12 | 0 |
| test_validation.py | 45 | 45 | 0 |
| test_integration.py | 17 | 17 | 0 |
| test_application_controller.py | 13 | 13 | 0 |
| **Total** | **101** | **101** | **0** |

### 12.3 Final Execution Summary

| Metric | Result |
|---|---|
| Execution date | 10 December 2026 |
| Total automated tests | 101 |
| Passed | 101 |
| Failed | 0 |
| Pass rate | 100% |
| Execution time | 0.08 seconds |
| Execution platform | macOS |
| Python version | 3.14.10 |
| Pytest version | 9.2.0 |

Actual Pytest execution summary:

    ============================== 101 passed in 0.08s ==============================

The complete execution evidence is available in:

[Final regression test output](final_regression_test_output.txt)

### 12.4 Regression Test Comparison

| Metric | Original suite | Final suite |
|---|---:|---:|
| Total automated tests | 88 | 101 |
| Passed | 88 | 101 |
| Failed | 0 | 0 |
| Pass rate | 100% | 100% |
| Additional controller tests | 0 | 13 |

The original test suite was retained and extended
with targeted application controller tests.

The increase in test count represents approximately
14.77% growth in the automated test suite.

Execution times are environment-dependent and
should not be interpreted as a controlled
performance benchmark.

---

## 13. Conversational User Interface Demonstrations

The Streamlit interface was launched successfully
on the local development environment.

Eleven demonstration screenshots were collected.

The following scenarios define the intended
demonstrations, expected responses and associated
evidence files.

### 13.1 Standard Currency Conversion

**User input:**

    Convert 100 USD to INR

**Expected behaviour:**

Convert the requested amount using the latest
available sample exchange rate.

**Expected result:**

    100 USD = 8,575.00 INR
    Exchange rate: 85.75
    Rate date: 2026-12-02

**Local verification:** Passed.

**Evidence:**

[Standard conversion screenshot](../screenshots/01_standard_conversion.png)

### 13.2 Conversational Context Retention

**User inputs:**

    Convert 100 USD to INR

    What about 250?

**Expected behaviour:**

Retain USD and INR as the source and target
currencies while updating the amount.

**Expected result:**

    250 USD = 21,437.50 INR

**Local verification:** Passed.

**Evidence:**

[Context retention screenshot](../screenshots/02_context_retention.png)

### 13.3 User Correction

**User inputs:**

    Convert 100 USD to INR

    Actually make it 500

**Expected behaviour:**

Update the conversion amount while preserving
the established currency pair.

**Expected result:**

    500 USD = 42,875.00 INR

**Local verification:** Passed.

**Evidence:**

[User correction screenshot](../screenshots/03_user_correction.png)

### 13.4 Missing Information Clarification

**User input:**

    Convert 100 USD

**Expected assistant behaviour:**

Request the missing target currency.

**Assistant clarification:**

    Which currency would you like to convert to?

**User follow-up:**

    INR

**Expected result:**

    100 USD = 8,575.00 INR

**Local verification:** Passed.

**Evidence:**

[Missing information screenshot](../screenshots/04_missing_information.png)

### 13.5 Ambiguous Currency Clarification

**User input:**

    Convert 100 dollars to INR

**Expected behaviour:**

Request clarification because the term dollars
can refer to multiple supported currencies.

**User follow-up:**

    USD

**Expected result:**

    100 USD = 8,575.00 INR

**Automated verification:** Passed.

**Screenshot content verification:** Pending final review.

**Evidence:**

[Ambiguous currency screenshot](../screenshots/05_ambiguous_currency.png)

### 13.6 Historical Currency Conversion

**User input:**

    Convert 100 USD to INR on 2026-12-01

**Expected behaviour:**

Retrieve the exchange rate for the specified date
instead of using the latest available rate.

**Expected result:**

    100 USD = 8,550.00 INR
    Exchange rate: 85.50
    Rate date: 2026-12-01

**Automated verification:** Passed.

**Screenshot content verification:** Pending final review.

**Evidence:**

[Historical conversion screenshot](../screenshots/06_historical_conversion.png)

### 13.7 Cross-Currency Conversion

**User input:**

    Convert 50 EUR to GBP

**Expected behaviour:**

Calculate the cross-currency exchange rate using
the USD-based sample exchange rate dataset.

**Expected result:**

    50 EUR = 43.68 GBP

**Automated verification:** Passed.

**Screenshot content verification:** Pending final review.

**Evidence:**

[Cross-currency conversion screenshot](../screenshots/07_cross_currency.png)

### 13.8 Negative Amount Handling

**User input:**

    Convert -100 USD to INR

**Expected behaviour:**

Reject the negative amount and return a structured
validation error.

**Expected status:**

    error

**Expected error code:**

    INVALID_AMOUNT

**Automated verification:** Passed.

**Screenshot content verification:** Pending final review.

**Evidence:**

[Negative amount screenshot](../screenshots/08_negative_amount.png)

### 13.9 Unavailable Exchange Rate Date

**User input:**

    Convert 100 USD to INR on 2025-01-01

**Expected behaviour:**

Return a meaningful error because exchange rates
are unavailable for the requested date.

**Observed response:**

    No exchange rates available for 2025-01-01.

**Local verification:** Passed.

**Evidence:**

[Unavailable date screenshot](../screenshots/09_unavailable_date.png)

### 13.10 Unsupported Conversational Request

**User input:**

    Please tell me a joke

**Expected behaviour:**

Return an unsupported request response without
repeating a previous currency conversion.

**Expected status:**

    error

**Expected error code:**

    UNKNOWN_REQUEST

**Local verification:** Passed.

**Evidence:**

[Unsupported request screenshot](../screenshots/10_unsupported_request.png)

### 13.11 Conversation Reset

**User input:**

    Reset

**Expected behaviour:**

Clear the active conversation context and
conversation history.

**Observed response:**

    Your conversation has been reset.
    You can start a new currency conversion.

A subsequent incomplete conversion request should
request the missing information rather than reuse
the previous conversation context.

**Local verification:** Passed.

**Evidence:**

[Conversation reset screenshot](../screenshots/11_conversation_reset.png)

### 13.12 Screenshot Evidence Summary

| ID | Screenshot | Scenario |
|---|---|---|
| S01 | 01_standard_conversion.png | Standard conversion |
| S02 | 02_context_retention.png | Context retention |
| S03 | 03_user_correction.png | User correction |
| S04 | 04_missing_information.png | Missing information |
| S05 | 05_ambiguous_currency.png | Ambiguous currency |
| S06 | 06_historical_conversion.png | Historical conversion |
| S07 | 07_cross_currency.png | Cross-currency conversion |
| S08 | 08_negative_amount.png | Negative amount |
| S09 | 09_unavailable_date.png | Unavailable date |
| S10 | 10_unsupported_request.png | Unsupported request |
| S11 | 11_conversation_reset.png | Conversation reset |

All eleven screenshot files are stored in the
project's `screenshots/` directory.

Screenshot file verification confirmed:

- Eleven valid PNG image files.
- Eleven distinct SHA-256 file checksums.
- Approximately 3.3 MB combined storage size.
- High-resolution screenshot dimensions.
- Successful GitHub repository synchronization.

File integrity verification does not independently
establish the correctness of the conversation
content displayed in every screenshot.

Final visual review is required before including
the screenshots in the technical report.

---

## 14. Negative and Edge Case Verification

| ID | Test scenario | Expected behaviour | Automated result |
|---|---|---|---|
| N01 | Negative amount | Reject invalid amount | PASS |
| N02 | Zero amount | Reject invalid amount | PASS |
| N03 | Unsupported currency | Return currency validation error | PASS |
| N04 | Missing target currency | Request clarification | PASS |
| N05 | Ambiguous currency | Request currency clarification | PASS |
| N06 | Unavailable rate date | Return controlled conversion error | PASS |
| N07 | Empty input | Handle missing input safely | PASS |
| N08 | Unsupported request | Prevent stale conversion reuse | PASS |
| N09 | Invalid session identifier | Return controlled error | PASS |
| N10 | Conversation reset | Clear previous context | PASS |
| N11 | Independent sessions | Prevent conversation state leakage | PASS |
| N12 | Malformed amount | Reject invalid amount format | PASS |
| N13 | Non-numeric amount | Reject invalid amount | PASS |

These scenarios represent selected coverage within
the existing automated test suite and should not
be counted as additional independent tests.

---

## 15. Defect Identification and Resolution

### 15.1 D01 – Negative Amount Handling

**Initial observed behaviour:**

A negative conversion amount could result in an
incorrect clarification requesting the amount.

**Root cause:**

Negative amount extraction was not consistently
handled before conversion request validation.

**Corrective action:**

Integrated non-positive amount detection and
structured amount validation into the request
processing flow.

**Verification:**

Negative and zero amount tests passed.

**Status:** Resolved.

### 15.2 D02 – Multi-Word Currency Recognition

**Initial issue:**

Some multi-word currency names required improved
recognition and normalization.

**Corrective action:**

Improved currency alias resolution and
clarification handling.

**Verification:**

The original integration verification recorded
five successful multi-word currency checks.

**Status:** Resolved for verified scenarios.

### 15.3 D03 – Malformed Amount Handling

**Initial issue:**

Malformed numeric inputs required consistent
validation.

**Corrective action:**

Applied numeric format validation before
conversion processing.

**Verification:**

Automated amount validation tests passed.

**Status:** Resolved for verified scenarios.

### 15.4 D04 – Non-Numeric Amount Handling

**Initial issue:**

Non-numeric amounts required controlled
validation responses.

**Corrective action:**

Improved amount normalization and validation.

**Verification:**

Automated validation tests passed.

**Status:** Resolved.

### 15.5 D05 – Unavailable Exchange Rate Date Errors

**Initial issue:**

Unavailable exchange rate dates could generate
generic error responses.

**Corrective action:**

Improved application controller handling of
currency conversion exceptions.

Meaningful exchange rate availability messages
are returned to the user.

**Verification:**

The unavailable date regression test passed.

The local Streamlit interface displayed:

    No exchange rates available for 2025-01-01.

**Status:** Resolved for verified scenarios.

### 15.6 D06 – Stale Conversion for Unsupported Requests

**Initial issue:**

An unsupported conversational request could
incorrectly repeat the previous conversion.

**Root cause:**

Previously stored conversion parameters could be
reused even when the current message contained
no valid conversion intent or parameter update.

**Corrective action:**

Added unsupported request detection before
reusing existing conversion context.

**Verification:**

The unsupported request regression test passed.

Local interface verification confirmed that an
unrelated request did not repeat a conversion.

**Status:** Resolved.

### 15.7 D07 – Conversation Reset Handling

**Initial issue:**

Text-based reset requests did not consistently
clear the active conversation.

**Corrective action:**

Added explicit reset command handling in the
application controller.

Synchronized Streamlit conversation state with
backend reset behaviour.

**Verification:**

Reset and post-reset clarification regression
tests passed.

Local Streamlit reset verification passed.

**Status:** Resolved.

### 15.8 D08 – Conversation History Recording

**Initial issue:**

Backend conversation history was not consistently
updated during message processing.

**Corrective action:**

Added recording of user messages and assistant
responses in the application controller.

**Verification:**

Conversation history regression tests passed.

**Status:** Resolved.

### 15.9 D09 – Greeting and Context Preservation

**Initial issue:**

Greeting messages could interfere with existing
conversion context or trigger unintended
conversion processing.

**Corrective action:**

Introduced explicit greeting handling and
preservation of existing conversion state.

**Verification:**

Initial greeting and greeting context preservation
regression tests passed.

Local greeting verification passed.

**Status:** Resolved.

### 15.10 D10 – Frontend Conversion Result Preservation

**Initial issue:**

A successful non-conversion response could clear
the stored latest conversion result.

**Corrective action:**

Updated Streamlit state management to store only
complete successful conversion results.

**Verification:**

Application startup and greeting interactions
were verified locally.

Dedicated visual verification of the sidebar
result after a greeting remains pending.

**Status:** Correction implemented.

### 15.11 D11 – Duplicate State Management Functions

**Initial issue:**

Duplicate function definitions were present
in the state management module.

**Corrective action:**

Removed duplicate definitions and retained
the required state management functionality.

**Verification:**

Conversation, controller and complete regression
test suites passed.

**Status:** Resolved.

### 15.12 D12 – Inconsistent Currency Configuration

**Initial issue:**

An unused static supported currency constant
did not match the exchange rate dataset.

**Corrective action:**

Removed the unused constant and retained
dataset-based supported currency validation.

**Verification:**

All validation and regression tests passed.

**Status:** Resolved.

### 15.13 Defect Resolution Summary

| Defect | Description | Status |
|---|---|---|
| D01 | Negative amount handling | Resolved |
| D02 | Multi-word currency recognition | Resolved for verified scenarios |
| D03 | Malformed amount handling | Resolved for verified scenarios |
| D04 | Non-numeric amount handling | Resolved |
| D05 | Unavailable rate date errors | Resolved for verified scenarios |
| D06 | Stale conversion reuse | Resolved |
| D07 | Conversation reset handling | Resolved |
| D08 | Conversation history recording | Resolved |
| D09 | Greeting context preservation | Resolved |
| D10 | Frontend conversion result preservation | Implemented; targeted UI verification pending |
| D11 | Duplicate state management functions | Resolved |
| D12 | Inconsistent currency configuration | Resolved |

---

## 16. JSON Response Contract Verification

The application uses a consistent response
structure containing four top-level fields.

Example response:

    {
        "status": "success",
        "message": "Conversion result",
        "data": {},
        "error": null
    }

### Supported Response Statuses

- success
- clarification
- error

### Verification Coverage

- Required response fields.
- Valid response status values.
- Data and error field consistency.
- JSON serialization.
- Successful conversion responses.
- Clarification responses.
- Error responses.
- Invalid response structure detection.

The Streamlit interface validates the response
contract before processing backend responses.

All implemented automated JSON response contract
tests passed.

The original integration verification also
recorded fifteen successful targeted JSON
contract checks.

---

## 17. Additional Integration and Quality Improvements

The following improvements were completed during
the final integration and documentation review:

- Improved application controller documentation.
- Improved conversation management documentation.
- Improved currency conversion engine documentation.
- Improved exchange rate repository documentation.
- Improved validation and clarification documentation.
- Improved response generation documentation.
- Removed duplicate state management functions.
- Removed unnecessary tracked Python cache files.
- Updated repository ignore rules.
- Standardized dependency configuration.
- Updated the Streamlit session management flow.
- Added application controller regression tests.
- Updated project architecture diagrams.
- Updated the project README.
- Preserved original regression evidence.
- Updated final regression execution evidence.
- Collected conversational demonstration screenshots.
- Corrected screenshot image formats.

The complete automated test suite passed following
the application and documentation improvements.

---

## 18. Individual Testing Contributions

### 18.1 Original Automated Testing Contributions

The original project testing contributions
included validation, clarification, response
generation and integration testing.

Member 4 implemented the original validation
and integration test suites.

| Contribution | Test count |
|---|---:|
| Original conversation and state management tests | 14 |
| Original currency conversion engine tests | 12 |
| Validation and response generation tests | 45 |
| Integration tests | 17 |
| Original automated test suite | 88 |

### 18.2 Member 4 Testing Contribution

Original responsibilities included:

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

| Contribution | Test count |
|---|---:|
| Validation unit tests | 45 |
| Integration tests | 17 |
| Total original testing contribution | 62 |

The original contribution represented:

    (62 / 88) × 100 = 70.45%

of the original automated test suite.

### 18.3 Additional Controller Testing Contribution

The final application controller improvements
introduced thirteen additional regression tests.

These tests were added by Sonam Chhikara to
verify corrected controller behaviour and
preserve existing functionality.

| Contribution | Test count |
|---|---:|
| Original automated test suite | 88 |
| Additional controller regression tests | 13 |
| Final automated test suite | 101 |

### 18.4 Final Test Suite Distribution

| Test area | Test count | Percentage |
|---|---:|---:|
| Conversation and state management | 14 | 13.86% |
| Currency conversion engine | 12 | 11.88% |
| Validation and response generation | 45 | 44.55% |
| Integration testing | 17 | 16.83% |
| Application controller regression | 13 | 12.87% |
| Total | 101 | Approximately 100% |

Percentages may differ slightly from 100%
because of rounding.

These percentages describe automated test case
distribution and do not represent overall
individual project contribution.

The final individual contribution matrix
will include implementation responsibilities,
source files, functions, Git commit references
and demonstration video timestamps.

---

## 19. Test Execution Instructions

Execute the following commands from the project
root directory.

### 19.1 Synchronize Project Dependencies

    uv sync --locked

### 19.2 Verify Environment

    uv --version

    uv run python --version

    uv run pytest --version

    uv run streamlit --version

### 19.3 Conversation Tests

    uv run pytest tests/test_conversation.py -v

### 19.4 Currency Conversion Engine Tests

    uv run pytest tests/test_currency_engine.py -v

### 19.5 Validation Tests

    uv run pytest tests/test_validation.py -v

### 19.6 Integration Tests

    uv run pytest tests/test_integration.py -v

### 19.7 Application Controller Tests

    uv run pytest tests/test_application_controller.py -v

### 19.8 Complete Regression Test Suite

    uv run pytest -v

### 19.9 Save Regression Execution Evidence

    uv run pytest -v --color=no > docs/final_regression_test_output.txt 2>&1

### 19.10 Launch Streamlit Application

    uv run streamlit run app.py

The Streamlit application can be accessed using
the local URL displayed in the terminal.

---

## 20. Testing Evidence

| Evidence | Location |
|---|---|
| Original regression results | docs/regression_test_output.txt |
| Final regression results | docs/final_regression_test_output.txt |
| Test results documentation | docs/test_results.md |
| High-level architecture | docs/architecture.png |
| Component architecture | docs/component_architecture.png |
| Conversation tests | tests/test_conversation.py |
| Currency conversion tests | tests/test_currency_engine.py |
| Validation tests | tests/test_validation.py |
| Integration tests | tests/test_integration.py |
| Controller regression tests | tests/test_application_controller.py |
| Conversational screenshots | screenshots/ |
| Dependency configuration | pyproject.toml |
| Dependency lock file | uv.lock |

### GitHub Repository

https://github.com/Khashif05293/currency-conversion-assistant

### Relevant Git Commits

| Commit | Description |
|---|---|
| 48cd10b | Application controller corrections and regression tests |
| 109913b | Code documentation and Streamlit session state improvements |
| 8ce7d3d | Architecture diagrams and technical design documentation |
| 76df256 | Final regression evidence with 101 passing tests |
| bbc7ef0 | Conversational demonstration screenshots |
| 80cfc06 | Screenshot optimization and PNG format corrections |

These commits provide traceability between
application improvements and testing evidence.

---

## 21. Testing Limitations

The following limitations apply to the
current implementation and verification:

- Exchange rates are based on a fixed sample dataset.
- Live exchange rate retrieval is not implemented.
- Historical conversion is limited to available dataset dates.
- Currency support is limited to currencies in the dataset.
- Conversation processing uses rule-based extraction.
- Arbitrary natural language expressions may not be recognized.
- Leading punctuation can affect request recognition.
- Conversation state is stored in memory.
- Conversation state is not persisted across application restarts.
- Distributed session management is not implemented.
- Large-scale concurrent user testing has not been performed.
- Automated browser-level interface testing is not implemented.
- Manual interface verification covers representative scenarios only.
- Individual screenshot content requires final visual review.
- Dedicated sidebar result preservation verification remains pending.
- BITS Prayogshala execution remains pending.
- Automated test execution time is not a production performance benchmark.
- Passing all implemented tests does not guarantee correctness for every possible input.

These limitations define the current Phase I
verification scope and provide opportunities
for future improvements.

---

## 22. BITS Prayogshala Verification

Institutional laboratory verification is required
as part of the assignment.

| Verification activity | Status |
|---|---|
| Access BITS Prayogshala | Pending |
| Verify execution environment | Pending |
| Configure project dependencies | Pending |
| Execute automated regression tests | Pending |
| Verify application execution | Pending |
| Capture laboratory screenshots | Pending |
| Record laboratory execution results | Pending |

This section will be updated after actual
execution in the BITS Prayogshala environment.

Local macOS execution results must not be
represented as institutional laboratory results.

---

## 23. AI Assistance Disclosure

AI-assisted tools were used to support:

- Application controller debugging.
- Code review and documentation improvements.
- Streamlit interface improvements.
- Regression test development.
- Technical documentation preparation.
- Architecture documentation.
- Test result organization.

The generated suggestions were reviewed and
integrated into the project.

Automated tests were executed in the actual
development environment to verify implemented
functionality.

AI-generated explanations and expected outputs
are not substitutes for actual execution evidence.

---

## 24. Final Verification Summary

| Verification area | Result |
|---|---|
| Conversation and state management tests | 14/14 passed |
| Currency conversion engine tests | 12/12 passed |
| Validation and response generation tests | 45/45 passed |
| Integration tests | 17/17 passed |
| Application controller regression tests | 13/13 passed |
| Complete automated regression suite | 101/101 passed |
| Automated test pass rate | 100% |
| Observed automated test failures | 0 |
| Local Streamlit application startup | Verified |
| Representative conversational interactions | Verified locally |
| Demonstration screenshots | 11 collected |
| Screenshot file formats | 11 valid PNG files |
| Individual screenshot content review | Pending |
| Architecture documentation | Completed |
| GitHub synchronization | Completed |
| BITS Prayogshala verification | Pending |

---

## 25. Conclusion

The integrated Currency Conversion Assistant
successfully passed all 101 automated tests
during the final local regression execution.

The final regression suite achieved a 100%
pass rate with zero observed test failures.

The original 88 automated tests were retained
and extended with thirteen application controller
regression tests.

The results demonstrate successful currency
conversion, validation, clarification, response
generation, conversation state management and
cross-module integration for the implemented
test scenarios.

The Streamlit application was successfully
launched and representative conversational
interactions were verified locally.

Eleven demonstration screenshots were collected
and stored in the GitHub repository.

The final local regression evidence, dependency
configuration and architecture documentation
support reproducibility and technical review.

BITS Prayogshala verification, final screenshot
content review and submission documentation
remain pending before assignment submission.
