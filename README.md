
# Currency Conversion Assistant

## BITS Pilani — Work Integrated Learning Programmes (WILP)

| Project Information | Details |
|---|---|
| Course | Conversational AI |
| Course Code | S1-26_AIMLCZG521 |
| Assignment | Assignment 1 |
| Phase | Phase I — Core Implementation |
| Group | 25 |
| Domain | Finance |
| Project | Currency Conversion Assistant |
| Version | 0.1.0 |

### Group Members

| Student Name | BITS Registration ID |
|---|---|
| Mohammed Khashif S. | 2025AA05293 |
| Neelofar Husain | 2025AB05277 |
| Sonam | 2025AA05567 |
| Anshul Sahu | 2025AA05906 |

---

## 1. Project Overview

The Currency Conversion Assistant is a task-oriented conversational AI
application that enables users to perform currency conversions through
natural-language interactions.

Unlike a traditional currency calculator, the assistant retains relevant
conversation context, handles follow-up requests, supports corrections,
clarifies ambiguous currency names, and requests missing information.

The application uses dated sample exchange rates to provide deterministic
and reproducible conversion results without relying on external financial
APIs.

The system provides a browser-based conversational interface implemented
using Streamlit and a modular Python backend.

---

## 2. Problem Statement

Traditional currency conversion tools require users to repeatedly enter
the amount, source currency, and target currency for every calculation.

This creates unnecessary effort when users want to modify an amount,
change a currency, or compare multiple conversion results.

The proposed conversational assistant addresses this problem by maintaining
session-specific context and allowing users to complete currency conversion
tasks through multi-turn natural-language conversations.

### Target Users

- International travellers.
- Students studying abroad.
- Individuals comparing foreign currency amounts.
- Small business users performing indicative currency calculations.
- Users who prefer conversational interfaces over traditional forms.

### Project Scope

The Phase I implementation focuses on:

- Text-based conversational currency conversion.
- Dated sample exchange rates.
- Rule-based natural-language understanding.
- Multi-turn context management.
- Missing information and ambiguity resolution.
- Input validation and structured error handling.
- Reproducible functional testing.

Live exchange rate retrieval, actual financial transactions, persistent
user accounts, and unrestricted general-purpose conversations are outside
the current implementation scope.

---

## 3. Project Objectives

- Extract conversion amounts and currency information from user messages.
- Maintain relevant conversation context across multiple turns.
- Support corrections to previously supplied information.
- Identify and clarify ambiguous currency names.
- Request missing conversion parameters.
- Validate amounts, currencies, and exchange rate dates.
- Perform accurate calculations using dated sample exchange rates.
- Provide a user-friendly conversational interface.
- Ensure reproducible installation, execution, and testing.
- Handle invalid and unsupported requests appropriately.

### Measurable Objectives

| Objective | Target |
|---|---|
| Standard conversion accuracy | Match expected results calculated from the sample dataset |
| Automated functional test pass rate | 100% of the implemented regression suite |
| Conversational scenario coverage | At least five distinct use cases |
| Negative and edge-case coverage | At least two negative or edge-case scenarios |
| Context retention | Preserve relevant conversion parameters across tested follow-up requests |
| Session isolation | Prevent conversion context from being shared between independent sessions |
| Missing information handling | Request required information before completing a conversion |
| Reproducibility | Install, execute, and test using the documented environment |

These objectives evaluate the defined Phase I functionality rather than
unrestricted natural-language understanding.

---

## 4. Functional Features

| Feature | Description |
|---|---|
| Currency conversion | Converts amounts between supported currencies |
| Natural-language input | Extracts conversion parameters from user messages |
| Context retention | Retains relevant information across conversation turns |
| Follow-up requests | Reuses previously supplied conversion parameters |
| User corrections | Updates previously supplied amounts or currencies |
| Missing information | Requests required conversion parameters |
| Currency clarification | Resolves ambiguous currency names |
| Input validation | Rejects invalid amounts and unsupported currencies |
| Historical conversion | Uses available dated sample exchange rates |
| Session isolation | Maintains independent conversation state |
| Conversation reset | Supports text-based reset commands and the New Conversation button |
| Greeting handling | Responds to supported greetings without replacing conversion context |
| Unsupported requests | Returns an appropriate fallback response |
| Conversation history | Maintains user and assistant messages during an active session |
| Structured responses | Returns consistent success, clarification, and error responses |
| Conversion result cards | Displays converted amount, exchange rate, and rate date |
| Example queries | Provides predefined requests through the sidebar |
| Latest conversion | Displays the latest successful conversion in the sidebar |
| Streamlit interface | Provides an interactive browser-based chat interface |

---

## 5. System Architecture

The application follows a modular architecture that separates presentation,
application orchestration, conversation management, business logic,
data access, validation, and response generation.

### 5.1 High-Level System Architecture

![High-Level System Architecture](docs/architecture.png)

*Figure 1: High-level architecture of the Currency Conversion Assistant.*

The high-level architecture consists of the following logical layers:

| Layer | Responsibility |
|---|---|
| Presentation layer | Accepts user messages and displays conversational responses |
| Application layer | Coordinates request processing and backend interactions |
| Conversational services | Extracts parameters, maintains context, validates requests, and generates responses |
| Conversion services | Retrieves exchange rates and performs currency calculations |
| Data and state layer | Provides dated sample rates and temporary conversation state |

The architecture separates the user interface from backend processing,
allowing individual components to be tested independently.

### 5.2 Detailed Component Architecture

![Detailed Component Architecture](docs/component_architecture.png)

*Figure 2: Component-level architecture and logical interactions.*

The component architecture identifies the Python modules responsible for
conversation processing, state management, validation, clarification,
currency conversion, rate retrieval, and response generation.

The application controller coordinates the processing pipeline and
returns a structured response to the Streamlit interface.

### 5.3 Processing Workflow

1. The user submits a natural-language message through Streamlit.
2. The application controller receives the message and session identifier.
3. Supported greetings and reset commands are handled where applicable.
4. Conversation-processing components extract conversion parameters.
5. Session state supplies previously entered information where applicable.
6. Clarification and validation components check the conversion request.
7. Missing or ambiguous information produces a clarification response.
8. Invalid or unsupported requests produce an error response.
9. For valid requests, the currency engine obtains the applicable exchange rate.
10. The conversion amount is calculated using Decimal arithmetic.
11. The successful conversion is stored in the session state.
12. The response generator prepares a structured response.
13. Streamlit displays the result, clarification, or error message.

Clarification and error responses may terminate the current processing
turn before the currency conversion engine is invoked.

### 5.4 Component Responsibilities

| Component | Source File | Responsibility |
|---|---|---|
| Presentation interface | `app.py` | Chat interface, frontend session state, result cards, sidebar, and reset controls |
| Application controller | `src/application_controller.py` | Request orchestration, backend integration, intent handling, and error handling |
| Conversation manager | `src/conversation_manager.py` | Rule-based parameter extraction, follow-up processing, and corrections |
| State manager | `src/state_manager.py` | Session-specific context, conversation history, and conversion history |
| Clarification service | `src/clarification.py` | Missing field identification and ambiguous currency resolution |
| Validation service | `src/validators.py` | Amount normalization, currency normalization, and input validation |
| Currency engine | `src/currency_engine.py` | Decimal-based currency conversion and rounding |
| Rate repository | `src/rate_repository.py` | Loading dated sample rates and calculating cross-currency exchange rates |
| Response generator | `src/response_generator.py` | Structured success, clarification, and error responses |
| Exchange rate dataset | `data/exchange_rates.csv` | Local dated sample exchange rate records |

### 5.5 Module Interfaces

The following interfaces represent important integration boundaries.

| Component | Interface | Purpose |
|---|---|---|
| Application controller | `initialize_application()` | Initializes application dependencies |
| Application controller | `process_user_message(user_message, session_id)` | Processes a conversational request |
| Application controller | `reset_application_session(session_id)` | Resets backend conversation state |
| Conversation manager | `process_followup()` | Processes follow-up information using conversation context |
| State manager | `get_state(session_id)` | Retrieves session-specific state |
| State manager | `update_state(session_id, updates)` | Updates relevant conversation parameters |
| State manager | `reset_state(session_id)` | Clears stored session context |
| State manager | `save_conversion(session_id, result)` | Stores a successful conversion |
| State manager | `add_message(session_id, role, message)` | Records a conversation message |
| Clarification service | `identify_missing_fields(data)` | Identifies required information that is missing |
| Clarification service | `clarify_currency_name()` | Resolves or clarifies a currency name |
| Validation service | `normalize_amount(amount)` | Normalizes and validates a conversion amount |
| Validation service | `get_supported_currencies()` | Retrieves supported currencies from the dataset |
| Currency engine | `convert_currency(amount, from_currency, to_currency, date)` | Calculates the converted amount |
| Rate repository | `load_rates(date)` | Loads sample rates for a specified date |
| Rate repository | `get_rate()` | Retrieves the applicable conversion rate |
| Response generator | `validate_conversion_request(data)` | Validates the conversion request |
| Response generator | `generate_conversion_response(result)` | Generates a successful conversion response |
| Response generator | `validate_response_contract(response)` | Checks the structured response format |

Some interfaces are shown without complete parameter lists for readability.
The source code and function docstrings define the authoritative signatures.

### 5.6 Conversation State Design

Each conversation is associated with a unique session identifier.

The backend maintains the following session-specific information:

| State Field | Purpose |
|---|---|
| `amount` | Most recently supplied conversion amount |
| `from_currency` | Source currency |
| `to_currency` | Target currency |
| `rate_date` | Selected sample exchange rate date |
| `last_result` | Most recent successful conversion result |
| `pending_field` | Information awaiting clarification |
| `conversation_history` | Recorded user and assistant messages |
| `conversion_history` | Successful conversion records |

State management follows these principles:

- Each session maintains independent conversation context.
- Follow-up requests reuse relevant previously supplied information.
- Corrections update the affected parameters.
- Unrelated parameters are preserved during partial updates.
- Missing information is requested before conversion.
- Defensive copies protect internal state from unintended external changes.
- Reset operations clear the relevant conversation state.
- Conversation state is stored in memory rather than persistent storage.

The Streamlit interface maintains frontend session information using
`st.session_state`.

The application controller and state manager maintain backend conversation
context. Frontend reset handling synchronizes the visible chat with the
backend reset operation.

### 5.7 Structured Response Contract

Application responses use a consistent JSON-compatible dictionary format.

| Field | Description |
|---|---|
| `status` | Indicates success, clarification, or error |
| `message` | Human-readable assistant response |
| `data` | Structured result data when applicable |
| `error` | Error identifier when applicable |

Example successful conversion response:

```json
{
    "status": "success",
    "message": "100 USD = 8575.00 INR",
    "data": {
        "amount": 100.0,
        "from_currency": "USD",
        "to_currency": "INR",
        "exchange_rate": 85.75,
        "converted_amount": 8575.0,
        "rate_date": "2026-12-02"
    },
    "error": null
}
```

The example illustrates the response structure. Actual message formatting
is determined by the response generator.

Clarification responses request additional information without returning
a completed conversion.

Error responses provide an appropriate error identifier and user-facing
message.

The response contract allows the user interface to handle different
response types consistently.

---

## 6. Technical Modules and Team Responsibilities

The project is divided into four technical responsibility areas.

| Member | Technical Responsibility | Primary Files |
|---|---|---|
| Member 1 | Conversation and State Management | `conversation_manager.py`, `state_manager.py` |
| Member 2 | Currency Conversion Engine and Rate Repository | `currency_engine.py`, `rate_repository.py`, `exchange_rates.csv` |
| Member 3 — Sonam | Streamlit UI and Application Integration | `app.py`, `application_controller.py`, `test_application_controller.py` |
| Member 4 | Clarification, Validation, Response Generation and Testing | `clarification.py`, `validators.py`, `response_generator.py`, `test_validation.py`, `test_integration.py` |

All four technical responsibility areas have been implemented and integrated.

Detailed individual ownership, registration numbers, commit references,
technical challenges, and video timestamps will be recorded in the final
assignment contribution matrix.

The remaining individual module ownership assignments require final
team confirmation.

### 6.1 Conversation and State Management

Responsibilities include:

- Rule-based natural-language processing.
- Conversion parameter extraction.
- Conversation context retention.
- Follow-up request handling.
- User correction handling.
- Session-specific state management.
- Conversation and conversion history.

### 6.2 Currency Conversion Engine and Rate Repository

Responsibilities include:

- Loading dated sample exchange rates.
- Retrieving direct and cross-currency exchange rates.
- Validating conversion parameters.
- Performing Decimal-based calculations.
- Rounding conversion results.
- Handling unavailable exchange rates.

### 6.3 Streamlit UI and Application Integration

Responsibilities include:

- Interactive conversational user interface.
- Session initialization and management.
- Displaying conversation history.
- Displaying structured conversion results.
- Frontend and backend reset synchronization.
- Coordinating backend modules.
- Handling application-level errors.
- Integrating application dependencies and execution workflow.
- Application controller regression testing.
- Application controller defect resolution.
- Repository cleanup and documentation improvements.
- Architecture documentation.
- Regression verification and demonstration evidence collection.

### 6.4 Clarification, Validation and Response Generation

Responsibilities include:

- Currency name clarification.
- Missing information identification.
- Amount and currency validation.
- Structured response generation.
- Negative and edge-case testing.
- Integration and regression testing.

The responsibility areas identify primary ownership. Individual
contributions and cross-component improvements must be supported by
repository history and the final contribution matrix.

---

## 7. Technology Stack and Design Decisions

### 7.1 Technology Selection

| Technology | Version or Type | Purpose |
|---|---|---|
| Python | 3.14.10 in the tested environment | Application development |
| Streamlit | 1.54.0 | Browser-based conversational interface |
| Rule-based NLP | Regular expressions and deterministic rules | Intent and parameter extraction |
| Python dictionaries | Standard library data structures | Session-specific conversation state |
| Decimal | Python standard library | Currency calculations |
| CSV | Local structured dataset | Dated sample exchange rates |
| Pytest | 9.2.0 | Automated testing |
| uv | 0.13.13 in the tested environment | Dependency management |
| Git and GitHub | Version control | Collaboration and contribution tracking |

### 7.2 Technology Decision Table

| Design Area | Selected Approach | Alternative Considered | Justification | Trade-off |
|---|---|---|---|---|
| User interface | Streamlit | Flask or custom web frontend | Rapid development using Python with minimal frontend complexity | Less control over custom frontend behaviour |
| Language understanding | Rule-based NLP | Hosted LLM or trained NLP model | Deterministic, explainable, and reproducible processing | Limited coverage of unrestricted language |
| Conversation memory | In-memory dictionaries | Database or Redis | Simple session-specific state management | State is lost when the backend process restarts |
| Exchange rate source | Local dated CSV | Live exchange rate API | Reproducible results without external service dependency | Limited currencies and historical dates |
| Currency arithmetic | Decimal | Binary floating-point arithmetic | Consistent decimal calculation and rounding | Additional numerical processing overhead |
| Response format | JSON-compatible dictionaries | Unstructured text responses | Consistent integration and response validation | Requires explicit response schema maintenance |
| Testing | Pytest | Manual-only testing | Repeatable unit, integration, and regression tests | Test coverage depends on implemented scenarios |
| Dependency management | uv and lock file | Unlocked pip installation | Reproducible dependency resolution and environment setup | Requires familiarity with uv |
| Application structure | Modular Python application | Distributed microservices | Appropriate complexity for the Phase I scope | Components are not independently deployed |

### 7.3 Design Approach

Phase I uses a deterministic, rule-based conversational architecture
rather than a hosted large language model.

This approach provides:

- Explainable conversational behaviour.
- Predictable conversion results.
- Low computational requirements.
- No external financial API dependency.
- Reproducible functional testing.
- Clear separation of technical responsibilities.

The primary trade-off is limited understanding of unrestricted
natural-language expressions compared with an LLM-based system.

### 7.4 Deployment Design

The application is designed to run as a Streamlit application within
a Python environment.

The frontend and backend modules execute within the application process.

The current architecture does not require:

- A separate backend web server.
- An external database.
- An external exchange rate API.
- Financial API credentials.
- GPU-based model inference.

This deployment approach reduces setup complexity for academic
development, testing, and demonstration.

The application has been executed successfully in the local macOS
development environment.

BITS Prayogshala verification has been assigned to another team member.
Institutional laboratory execution evidence remains pending.

---

## 8. Project Structure

```text
currency-conversion-assistant/
|
|-- app.py
|-- README.md
|-- pyproject.toml
|-- requirements.txt
|-- uv.lock
|-- .python-version
|-- .gitignore
|-- .env.example
|
|-- data/
|   |-- exchange_rates.csv
|
|-- docs/
|   |-- architecture.png
|   |-- component_architecture.png
|   |-- test_results.md
|   |-- regression_test_output.txt
|   |-- final_regression_test_output.txt
|
|-- src/
|   |-- __init__.py
|   |-- application_controller.py
|   |-- conversation_manager.py
|   |-- state_manager.py
|   |-- currency_engine.py
|   |-- rate_repository.py
|   |-- clarification.py
|   |-- validators.py
|   |-- response_generator.py
|   |
|   |-- currency_conversion_assistant/
|       |-- __init__.py
|
|-- tests/
|   |-- test_application_controller.py
|   |-- test_conversation.py
|   |-- test_currency_engine.py
|   |-- test_integration.py
|   |-- test_validation.py
|
|-- screenshots/
    |-- 01_standard_conversion.png
    |-- 02_context_retention.png
    |-- 03_user_correction.png
    |-- 04_missing_information.png
    |-- 05_ambiguous_currency.png
    |-- 06_historical_conversion.png
    |-- 07_cross_currency.png
    |-- 08_negative_amount.png
    |-- 09_unavailable_date.png
    |-- 10_unsupported_request.png
    |-- 11_conversation_reset.png
```

The repository contains source code, dependency configuration,
architecture documentation, automated tests, regression logs,
and conversational demonstration screenshots.

The final technical report and institutional laboratory evidence
will be finalized during submission preparation.

---

## 9. Installation and Setup

### Prerequisites

- Git.
- Python 3.14 or a uv-managed Python installation.
- uv package manager.
- Web browser.

No external exchange rate API or API key is required.

### Step 1 — Clone the Repository

```bash
git clone https://github.com/Khashif05293/currency-conversion-assistant.git
cd currency-conversion-assistant
```

Access to the repository is required.

### Step 2 — Install uv

For macOS users with Homebrew:

```bash
brew install uv
```

Alternatively, follow the official installation instructions:

https://docs.astral.sh/uv/getting-started/installation/

Verify the installation:

```bash
uv --version
```

### Step 3 — Install Python

```bash
uv python install 3.14
```

### Step 4 — Synchronize Dependencies

```bash
uv sync --locked
```

This command creates the project virtual environment and installs
the dependencies recorded in the lock file, including development
dependencies such as Pytest.

### Step 5 — Verify the Environment

```bash
uv --version
uv run python --version
uv run streamlit --version
uv run pytest --version
```

The locally verified environment uses:

```text
Python: 3.14.10
Streamlit: 1.54.0
Pytest: 9.2.0
uv: 0.13.13
```

### Step 6 — Launch the Application

```bash
uv run streamlit run app.py
```

Open the local URL displayed in the terminal.

The default Streamlit URL is:

```text
http://localhost:8501
```

If the default port is occupied, Streamlit may select another port.

### Step 7 — Stop the Application

Press Ctrl+C in the terminal.

---

## 10. Supported Currencies

| Currency Code | Currency Name |
|---|---|
| USD | United States Dollar |
| INR | Indian Rupee |
| EUR | Euro |
| GBP | British Pound Sterling |
| JPY | Japanese Yen |
| AUD | Australian Dollar |
| CAD | Canadian Dollar |
| SGD | Singapore Dollar |
| AED | United Arab Emirates Dirham |

### Exchange Rate Dataset

Location:

```text
data/exchange_rates.csv
```

The Phase I dataset contains 18 sample exchange rate records covering
nine currencies and two observation dates:

- 2026-12-01
- 2026-12-02

USD is used as the reference currency.

The dataset contains the following columns:

```text
date,base_currency,currency,rate
```

The assistant uses the latest available sample date when a specific
date is not supplied and no previously selected date applies.

### Important Disclaimer

The exchange rates are sample values used for academic development
and testing.

They are not live or verified financial market rates and must not
be used for actual financial transactions.

---

## 11. Currency Conversion Method

The application uses the following conversion formula:

```text
Converted Amount = Original Amount x Exchange Rate
```

For cross-currency conversions using USD-based sample rates:

```text
Exchange Rate = Target Currency Rate / Source Currency Rate
```

Example:

```text
Amount: 100 USD
Target Currency: INR
Sample Exchange Rate: 85.75
Rate Date: 2026-12-02

Converted Amount = 100 x 85.75
Converted Amount = 8575.00 INR
```

Cross-currency example:

```text
Amount: 50 EUR
Target Currency: GBP

EUR Sample Rate: 0.87
GBP Sample Rate: 0.76
Rate Date: 2026-12-02

Exchange Rate = 0.76 / 0.87

Converted Amount = 50 x (0.76 / 0.87)
Converted Amount = 43.68 GBP
```

Decimal arithmetic and ROUND_HALF_UP rounding are used to provide
consistent results rounded to two decimal places.

---

## 12. Conversational Use Cases

The following scenarios define expected Phase I behaviour.

Start a new conversation before each independent scenario.

The example responses describe expected behaviour and are not
intended to reproduce every character of the generated response.

All five core conversational scenarios have been verified through
backend execution.

### Use Case 1 — Standard Currency Conversion

```text
User: Convert 100 USD to INR

Expected:
100 USD = 8575.00 INR
Rate Date: 2026-12-02
```

Success criteria:

The assistant extracts all required parameters and returns the
correct converted amount and applicable sample rate date.

Verification status: Passed.

Evidence:

[Standard conversion screenshot](screenshots/01_standard_conversion.png)

### Use Case 2 — Multi-Turn Context Retention

```text
User: Convert 100 USD to INR

Expected:
100 USD = 8575.00 INR

User: What about 250?

Expected:
250 USD = 21437.50 INR
```

Success criteria:

The assistant retains the source and target currencies and updates
the conversion amount without requesting repeated information.

Verification status: Backend verification passed.

Screenshot replacement is required to capture the complete
multi-turn conversation.

Evidence:

[Context retention screenshot](screenshots/02_context_retention.png)

### Use Case 3 — User Correction

```text
User: Convert 100 USD to INR

Expected:
100 USD = 8575.00 INR

User: Actually make it 500

Expected:
500 USD = 42875.00 INR
```

Success criteria:

The assistant replaces the previous amount while preserving the
remaining conversion parameters.

Verification status: Backend verification passed.

Screenshot replacement is required to capture the complete
correction sequence.

Evidence:

[User correction screenshot](screenshots/03_user_correction.png)

### Use Case 4 — Missing Information

```text
User: Convert 100 USD

Expected:
Assistant requests the target currency.

User: INR

Expected:
100 USD = 8575.00 INR
```

Success criteria:

The assistant identifies the missing parameter and completes the
conversion after receiving clarification.

Verification status: Backend verification passed.

Screenshot replacement is required using a fresh conversation
without previously stored currency information.

Evidence:

[Missing information screenshot](screenshots/04_missing_information.png)

### Use Case 5 — Ambiguous Currency Clarification

```text
User: Convert 100 dollars to INR

Expected:
Assistant requests clarification of the ambiguous dollar currency.

User: USD

Expected:
100 USD = 8575.00 INR
```

Success criteria:

The assistant does not silently assume an ambiguous source currency
and completes the conversion after receiving an explicit currency code.

Verification status: Backend verification passed.

The screenshot must include both the clarification question
and the completed conversion.

Evidence:

[Ambiguous currency screenshot](screenshots/05_ambiguous_currency.png)

### Additional Use Case — Historical Conversion

```text
User: Convert 100 USD to INR on 2026-12-01

Expected:
100 USD = 8550.00 INR
Rate Date: 2026-12-01
```

Success criteria:

The assistant retrieves and applies the requested dated sample rate.

Evidence:

[Historical conversion screenshot](screenshots/06_historical_conversion.png)

### Additional Use Case — Cross-Currency Conversion

```text
User: Convert 50 EUR to GBP

Expected in a fresh conversation:
50 EUR = 43.68 GBP
Rate Date: 2026-12-02
```

Success criteria:

The assistant calculates the applicable cross-currency exchange rate
using the USD-based sample dataset.

The collected demonstration screenshot uses the previously
selected historical rate date of 2026-12-01.

For that date, the correct conversion is:

```text
50 EUR = 43.60 GBP
Rate Date: 2026-12-01
```

This demonstrates retention of the selected exchange rate date.

Evidence:

[Cross-currency conversion screenshot](screenshots/07_cross_currency.png)

### Additional Use Case — Conversation Reset

```text
User: Convert 100 USD to INR

Expected:
100 USD = 8575.00 INR

User: Reset

Expected:
Conversation reset confirmation.

User: Convert 100 USD

Expected:
Assistant requests the target currency.
```

Success criteria:

The assistant clears the previous conversation context and does not
reuse the target currency from the reset conversation.

Evidence:

[Conversation reset screenshot](screenshots/11_conversation_reset.png)

---

## 13. Automated Testing

The project uses Pytest for unit testing, integration testing,
validation testing, and regression testing.

### Run All Tests

```bash
uv run pytest -v
```

### Run Tests with a Concise Summary

```bash
uv run pytest -q
```

### Run Individual Test Modules

Application controller:

```bash
uv run pytest tests/test_application_controller.py -v
```

Conversation and state management:

```bash
uv run pytest tests/test_conversation.py -v
```

Currency conversion engine:

```bash
uv run pytest tests/test_currency_engine.py -v
```

Application integration:

```bash
uv run pytest tests/test_integration.py -v
```

Clarification and validation:

```bash
uv run pytest tests/test_validation.py -v
```

### Regression Test Results

| Test Module | Passed Tests | Failed Tests |
|---|---:|---:|
| Application Controller | 13 | 0 |
| Conversation and State Management | 14 | 0 |
| Currency Conversion Engine | 12 | 0 |
| Application Integration | 17 | 0 |
| Clarification and Validation | 45 | 0 |
| **Total** | **101** | **0** |

Latest verified local regression results:

```text
Total Tests: 101
Passed: 101
Failed: 0
Pass Rate: 100%
Execution Time: 0.08 seconds
```

Actual Pytest execution summary:

```text
============================== 101 passed in 0.08s ==============================
```

### Final Testing Environment

| Component | Version or Description |
|---|---|
| Testing date | 10 December 2026 |
| Operating system | macOS |
| Architecture | Apple Silicon ARM64 |
| Python | 3.14.10 |
| Pytest | 9.2.0 |
| Streamlit | 1.54.0 |
| uv | 0.13.13 |
| Git | 2.54.0 |
| Development environment | Visual Studio Code |
| Exchange rate source | Local sample CSV dataset |

### Regression Test Comparison

| Metric | Original Suite | Final Suite |
|---|---:|---:|
| Total automated tests | 88 | 101 |
| Passed | 88 | 101 |
| Failed | 0 | 0 |
| Pass rate | 100% | 100% |
| Additional controller tests | 0 | 13 |

The original baseline contained 88 tests.

An additional 13 application controller regression tests were
introduced to verify:

- Initial greeting handling.
- Greeting context preservation.
- Standard conversion processing.
- Follow-up amount changes.
- User corrections.
- Unsupported requests.
- Unavailable exchange rate dates.
- Conversation history.
- Text-based conversation reset.
- Clarification after reset.
- Session isolation.
- Invalid session identifiers.
- Invalid reset session identifiers.

The complete 101-test suite passed after the application corrections,
documentation improvements, and Streamlit session synchronization.

Execution time is environment-dependent and may vary between runs.

### Evaluation Metrics

Functional test pass rate:

```text
Pass Rate = (Passed Tests / Executed Tests) x 100
```

The latest verified local result is:

```text
Pass Rate = (101 / 101) x 100
Pass Rate = 100%
```

Additional scenario-level evaluation criteria:

| Metric | Evaluation Method |
|---|---|
| Conversion accuracy | Compare actual converted amounts with expected sample calculations |
| Task completion | Verify that the requested conversion is completed successfully |
| Context retention | Verify that relevant parameters remain available across turns |
| Correction handling | Verify that corrected values replace previous values |
| Clarification effectiveness | Verify that missing or ambiguous information is requested |
| Invalid input rejection | Verify that invalid requests produce appropriate errors |
| Session isolation | Verify that independent sessions do not share conversion context |
| Reset correctness | Verify that previous conversion context is cleared |

The automated test pass rate measures the implemented test suite.

It does not establish unrestricted natural-language accuracy,
production reliability, exhaustive code coverage, or exhaustive
user-interface coverage.

### Test Evidence

| Evidence | Description |
|---|---|
| [Detailed Test Results](docs/test_results.md) | Testing methodology, environment, test results, defect resolutions and limitations |
| [Original Regression Results](docs/regression_test_output.txt) | Original baseline of 88 passing automated tests |
| [Final Regression Results](docs/final_regression_test_output.txt) | Final local regression execution with 101 passing automated tests |

The original regression evidence has been preserved.

The final regression evidence has been updated and committed
to the repository.

The detailed test documentation includes the original and final
test suites, individual testing contributions, defect resolutions,
and remaining verification activities.

Screenshot review findings and institutional laboratory results
will be reconciled with the test documentation before final submission.

---

## 14. Negative and Edge-Case Testing

| Input or Condition | Expected Behaviour |
|---|---|
| Negative amount | Reject the conversion |
| Zero amount | Reject the conversion |
| Invalid numeric amount | Display a validation error |
| Unsupported currency | Display an appropriate error |
| Missing target currency | Request clarification |
| Ambiguous currency name | Request clarification |
| Invalid date format | Reject the invalid date |
| Unavailable sample rate date | Report that the requested date is unavailable |
| Empty input | Reject or ignore the empty request as appropriate |
| Unsupported conversational request | Return a fallback response |
| Greeting after a conversion | Preserve the previous conversion context |
| Separate user sessions | Maintain independent conversation state |
| Text-based reset command | Clear conversation context and synchronize visible chat |
| New Conversation button | Start a fresh conversation |
| Invalid session identifier | Return an appropriate application-level error |

### Defect Identification and Resolution

| Defect | Corrective Action | Verification Status |
|---|---|---|
| Negative amount handling | Improved non-positive amount detection and validation | Resolved |
| Multi-word currency recognition | Improved currency alias resolution | Resolved for tested scenarios |
| Malformed amount handling | Applied numeric format validation | Resolved for tested scenarios |
| Non-numeric amount handling | Improved amount normalization | Resolved |
| Generic unavailable date errors | Preserved meaningful conversion exception messages | Resolved for tested scenarios |
| Stale conversion for unsupported requests | Added unsupported request detection | Resolved |
| Text-based reset handling | Added explicit reset processing and frontend synchronization | Resolved |
| Missing conversation history | Added user and assistant message recording | Resolved |
| Greeting context handling | Added explicit greeting processing | Resolved |
| Latest conversion result preservation | Updated frontend result handling | Implemented; targeted UI verification pending |
| Duplicate state management functions | Removed duplicate definitions | Resolved |
| Inconsistent currency configuration | Removed unused static currency configuration | Resolved |

Detailed defect descriptions, corrective actions, and verification
results are available in:

[Detailed Test Results](docs/test_results.md)

### Local User Interface Verification

Manual Streamlit testing has included:

- Standard currency conversion.
- Follow-up amount changes.
- User corrections.
- Greeting handling.
- Unsupported conversational requests.
- Unavailable sample rate dates.
- Text-based conversation reset.
- Missing information clarification.
- Completion of a pending conversion.
- New Conversation button.
- Sidebar example queries.

Five core conversational scenarios were also verified through
backend execution.

### Demonstration Screenshots

Eleven PNG screenshots have been collected and committed.

Visual review identified incomplete sequences in screenshots
02–05. These screenshots require replacement before final submission.

| Scenario | Evidence | Review Status |
|---|---|---|
| Standard conversion | [Screenshot](screenshots/01_standard_conversion.png) | Available |
| Context retention | [Screenshot](screenshots/02_context_retention.png) | Replace: follow-up missing |
| User correction | [Screenshot](screenshots/03_user_correction.png) | Replace: correction missing |
| Missing information | [Screenshot](screenshots/04_missing_information.png) | Replace: fresh session required |
| Ambiguous currency | [Screenshot](screenshots/05_ambiguous_currency.png) | Complete clarification follow-up |
| Historical conversion | [Screenshot](screenshots/06_historical_conversion.png) | Available |
| Cross-currency conversion | [Screenshot](screenshots/07_cross_currency.png) | Historical date retained: 43.60 GBP |
| Negative amount | [Screenshot](screenshots/08_negative_amount.png) | Available |
| Unavailable date | [Screenshot](screenshots/09_unavailable_date.png) | Available |
| Unsupported request | [Screenshot](screenshots/10_unsupported_request.png) | Available |
| Conversation reset | [Screenshot](screenshots/11_conversation_reset.png) | Available |

All eleven screenshot files have been verified as valid PNG images.

Screenshot 07 uses the retained 2026-12-01 rate date. A fresh
session using 2026-12-02 produces 43.68 GBP instead.

Screenshot file integrity and conversational correctness are
evaluated separately.

### BITS Prayogshala Verification

Institutional laboratory testing has been assigned to another
team member.

The following evidence remains pending:

- Institutional laboratory environment details.
- Project setup and dependency installation.
- Automated regression execution.
- Application startup and execution.
- Conversational demonstration screenshots.
- Laboratory test results documentation.

Local macOS results are not represented as institutional
laboratory results.

---

## 15. Current Limitations

- Exchange rates are sample values rather than live market rates.
- Only nine currencies are supported by the current dataset.
- Historical rates are available for two sample dates.
- Rule-based language processing supports a limited range of expressions.
- Unexpected punctuation and unsupported sentence structures may prevent
  successful intent or parameter extraction.
- Session state is maintained in memory rather than persistent storage.
- Session state is not designed for distributed multi-process deployment.
- Conversion results are rounded to two decimal places for all currencies.
- The system does not include transaction fees or bank-specific rates.
- No actual currency exchange or financial transaction is performed.
- Automated tests do not provide exhaustive browser-level UI coverage.
- Production-scale performance and concurrency have not been evaluated.
- Selected demonstration screenshots require replacement.
- Dedicated sidebar result preservation verification remains pending.
- BITS Prayogshala execution evidence remains pending.

These limitations define the current Phase I implementation scope
and identify opportunities for further improvement.

---

## 16. Proposed Phase II Enhancements

Potential enhancements include:

- Integration with an authorized exchange rate API.
- Expanded currency and historical rate coverage.
- Improved natural-language understanding.
- Hybrid rule-based and LLM-assisted conversation processing.
- Persistent conversation memory.
- Improved intent recognition and clarification.
- Improved punctuation and input normalization.
- Enhanced evaluation using realistic conversation datasets.
- Automated browser-level user interface testing.
- Application monitoring and logging.
- Improved deployment and scalability.
- Security and responsible AI controls.

These enhancements are proposed future work and are not claimed
as completed Phase I functionality.

---

## 17. Reproducibility and Dependency Management

The project uses uv as its primary package manager.

Dependency configuration files:

| File | Purpose |
|---|---|
| `pyproject.toml` | Project metadata and dependency declarations |
| `uv.lock` | Resolved and locked dependency versions |
| `requirements.txt` | Exported runtime dependencies |
| `.python-version` | Project Python version |
| `.env.example` | Placeholder for future environment configuration |
| `.gitignore` | Excludes local environments, caches, and sensitive configuration |

To reproduce the project environment:

```bash
uv sync --locked
```

To update the exported requirements file after an intentional
dependency change:

```bash
uv export --format requirements-txt --no-dev --no-emit-project --output-file requirements.txt
```

The lock file and requirements file should be generated through uv
rather than edited manually.

To verify the complete application:

```bash
uv run pytest -v
```

To launch the application:

```bash
uv run streamlit run app.py
```

To record regression execution evidence:

```bash
uv run pytest -v --color=no > docs/final_regression_test_output.txt 2>&1
```

The current application does not require external API credentials.

Generated Python cache files, virtual environments, local editor
configuration, and sensitive environment files are excluded
from version control.

---

## 18. Data Privacy and Responsible AI

- The project uses a local sample exchange rate dataset.
- No external financial transactions are executed.
- No external financial API credentials are required.
- Users should not enter sensitive personal or financial information.
- Sample conversion results are not financial advice.
- Conversation state is intended for temporary task completion.
- Conversation history is maintained in application memory.
- Credentials and local environment files must not be committed.

### AI Assistance Disclosure

Generative AI tools, including ChatGPT, were used to assist
with portions of project development and documentation.

AI-assisted activities included:

- System architecture planning.
- Application controller implementation and debugging.
- Streamlit interface development and improvements.
- Code review and documentation improvements.
- Defect identification and resolution.
- Regression test preparation.
- Architecture diagram preparation.
- README documentation.
- Test results documentation.
- Technical report preparation.

AI-assisted suggestions require human review and verification.

Implemented functionality was verified through automated
regression testing and representative manual application
execution.

The final local automated regression suite contains
101 passing tests.

Actual test execution and observed outputs are distinguished
from illustrative examples and expected responses.

AI-generated explanations and expected outputs are not
treated as substitutes for actual execution evidence.

All team members remain responsible for understanding,
reviewing, verifying, and explaining their respective
technical contributions.

Individual contributions are supported by source files,
Git commit history, test evidence, and the recorded
technical demonstration.

---

## 19. Repository and Submission Evidence

### GitHub Repository

https://github.com/Khashif05293/currency-conversion-assistant

### Project Documentation and Evidence

| Deliverable | Location |
|---|---|
| Project documentation | [README.md](README.md) |
| High-level architecture | [Architecture Diagram](docs/architecture.png) |
| Component architecture | [Component Diagram](docs/component_architecture.png) |
| Detailed test results | [Test Documentation](docs/test_results.md) |
| Original regression evidence | [Baseline Test Output](docs/regression_test_output.txt) |
| Final regression evidence | [Final Test Output](docs/final_regression_test_output.txt) |
| Conversational screenshots | [Screenshots Directory](screenshots/) |
| Exchange rate dataset | [Sample Dataset](data/exchange_rates.csv) |
| Automated tests | [Test Directory](tests/) |
| Dependency configuration | [pyproject.toml](pyproject.toml) |
| Dependency lock file | [uv.lock](uv.lock) |

### Development and Verification Milestones

| Git Commit | Description |
|---|---|
| c1ae733 | Streamlit interface and application controller implementation |
| b5f6774 | Dependency configuration and environment standardization |
| 7c9cf35 | Comprehensive README documentation |
| bb44b1c | Repository cleanup and Python cache removal |
| 48cd10b | Controller defect resolution and 13 additional regression tests |
| 109913b | Code documentation and Streamlit session synchronization |
| 8ce7d3d | System architecture diagrams and technical documentation |
| 76df256 | Final regression evidence with 101 passing tests |
| bbc7ef0 | Conversational demonstration screenshots |
| 80cfc06 | Screenshot optimization and PNG format corrections |
| d6f4c5d | Comprehensive test results documentation and defect resolutions |

These commits provide traceability for implementation,
integration, testing, and documentation improvements.

This table contains selected development milestones rather
than an exhaustive list of all individual team contributions.

Individual contribution attribution is documented separately
in the technical report and contribution matrix.

### Submission Readiness

| Deliverable | Current Status |
|---|---|
| Executable source code | Completed |
| Streamlit interface | Implemented and tested locally |
| Application controller | Implemented and tested |
| Conversation and state management | Implemented and tested |
| Currency conversion engine | Implemented and tested |
| Validation and clarification | Implemented and tested |
| Dependency configuration | Completed |
| Repository cleanup | Completed |
| Source code documentation | Completed |
| High-level architecture diagram | Completed |
| Component architecture diagram | Completed |
| Automated regression testing | 101/101 passed |
| Original regression evidence | Available |
| Final regression evidence | Available |
| Test results documentation | Updated |
| Five core conversational scenarios | Verified through backend execution |
| Conversation transcripts | Included in technical report draft |
| Application demonstration screenshots | 11 collected; screenshots 02–05 require replacement |
| BITS Prayogshala verification | Assigned; evidence pending |
| Technical report | Editable draft prepared |
| Individual contribution matrix | Final team confirmation pending |
| AI assistance disclosure | Documented; final team review pending |
| Microsoft Stream demonstration | Pending |
| Final technical report PDF | Pending |
| Final assignment Git tag | Pending |
| Faculty repository access verification | Pending |
| Final assignment submission | Pending |

### Technical Report

The editable technical report draft includes:

- Problem statement and project objectives.
- Functional requirements and conversational use cases.
- System and component architecture.
- Technology selection and design decisions.
- Implementation details and module interfaces.
- Conversation transcripts.
- Application screenshots.
- Automated test results.
- Defect identification and resolution.
- Individual technical contributions.
- AI assistance disclosure.
- Current limitations and proposed Phase II improvements.

The final report will incorporate institutional laboratory
execution evidence, confirmed individual contributions,
updated screenshots, and demonstration video details.

Final report PDF link: Pending final team review.

### Individual Contribution Matrix

The final contribution matrix will include:

- Student name.
- BITS registration number.
- Assigned technical responsibility.
- Implemented source files.
- Important functions and interfaces.
- Git commit or pull request references.
- Technical challenges encountered.
- Corrective actions and resolutions.
- Individual demonstration video timestamps.

Individual contributions must be verified against the actual
implementation and repository history.

### Microsoft Stream Demonstration

The project demonstration will include:

- Application startup and execution.
- Five core conversational use cases.
- Individual technical module explanations.
- Automated test execution.
- Technical challenges and resolutions.
- Equal participation from all four group members.

Target video duration: 12–20 minutes.

Microsoft Stream video link: Pending recording and upload.

Individual demonstration timestamps: Pending recording.

### Final Assignment Git Tag

The final Phase I repository snapshot will be identified
using the Git tag:

```text
assignment-1
```

The tag will be created after final implementation,
testing, documentation, and submission verification.

After all remaining changes have been reviewed and committed:

```bash
git tag -a assignment-1 -m "Conversational AI Assignment 1 - Phase I"
git push origin assignment-1
```

The final tag must identify the reviewed submission snapshot.

Do not create the final tag until the submission snapshot
is ready.

### Faculty Access Verification

Before assignment submission, the team will verify:

- Faculty access to the GitHub repository.
- Availability of the final assignment tag.
- Reproducibility of the application environment.
- Availability of the final technical report.
- Faculty access to the Microsoft Stream demonstration.
- Completeness of individual contribution documentation.
- Availability of BITS Prayogshala execution evidence.

The project will be considered submission-ready after
the remaining verification and documentation activities
have been completed.

---

## 20. References

1. BITS Pilani WILP — Conversational AI Assignment 1:
   Build and Evaluate a Task-Oriented Conversational AI System.

2. Python Documentation:
   https://docs.python.org/3/

3. Python Decimal Documentation:
   https://docs.python.org/3/library/decimal.html

4. Python Regular Expression Documentation:
   https://docs.python.org/3/library/re.html

5. Python CSV Documentation:
   https://docs.python.org/3/library/csv.html

6. Streamlit Documentation:
   https://docs.streamlit.io/

7. Pytest Documentation:
   https://docs.pytest.org/

8. uv Documentation:
   https://docs.astral.sh/uv/

9. Git Documentation:
   https://git-scm.com/doc

---

**Developed by Group 25**

BITS Pilani — Work Integrated Learning Programmes

Conversational AI — Assignment 1 — Phase I
