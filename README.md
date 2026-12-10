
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

---

## 1. Project Overview

The Currency Conversion Assistant is a task-oriented conversational AI
application that enables users to perform currency conversions through
natural-language interactions.

Unlike a traditional currency calculator, the assistant retains relevant
conversation context, handles follow-up requests, supports corrections,
clarifies ambiguous currency names, and requests missing information.

The application uses dated sample exchange rates to provide deterministic,
reproducible conversion results without relying on external financial APIs.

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

- International travellers
- Students studying abroad
- Individuals comparing foreign currency amounts
- Small business users performing indicative currency calculations
- Users who prefer conversational interfaces over traditional forms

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
| Conversation reset | Starts a new conversation through the UI |
| Structured responses | Displays conversion results and error messages |
| Streamlit interface | Provides an interactive browser-based chat interface |

---

## 5. System Architecture

The application follows a modular architecture that separates presentation,
conversation management, business logic, data access, validation, and
response generation.

### High-Level Architecture

```text
                     USER
                       |
                       v
              STREAMLIT CHAT UI
                    app.py
                       |
                       v
            APPLICATION CONTROLLER
          application_controller.py
                       |
          +------------+------------+
          |                         |
          v                         v
   CONVERSATION MANAGER       STATE MANAGER
          |                         |
          +------------+------------+
                       |
                       v
          CLARIFICATION & VALIDATION
                       |
                       v
              CURRENCY ENGINE
                       |
                       v
              RATE REPOSITORY
                       |
                       v
          SAMPLE EXCHANGE RATE DATA
                       |
                       v
              RESPONSE GENERATOR
                       |
                       v
              STREAMLIT CHAT UI
                       |
                       v
                     USER
```

The diagram represents the logical processing flow. The application
controller coordinates interactions between the individual modules.

### Processing Workflow

1. The user submits a natural-language message through Streamlit.
2. The application controller receives the message and session identifier.
3. Conversation-processing components extract relevant conversion parameters.
4. Session state provides previously supplied information where applicable.
5. Clarification and validation components check the conversion request.
6. Missing or ambiguous information is requested from the user.
7. The currency engine retrieves the applicable dated exchange rate.
8. The conversion amount is calculated using Decimal arithmetic.
9. The response generator prepares a structured response.
10. Streamlit displays the result or clarification message.

---

## 6. Technical Modules and Team Responsibilities

| Member | Technical Module | Primary Files |
|---|---|---|
| Member 1 | Conversation and State Management | `conversation_manager.py`, `state_manager.py` |
| Member 2 | Currency Conversion Engine and Rate Repository | `currency_engine.py`, `rate_repository.py`, `exchange_rates.csv` |
| Member 3 | Streamlit UI and Application Integration | `app.py`, `application_controller.py` |
| Member 4 | Clarification, Validation, Response Generation and Testing | `clarification.py`, `validators.py`, `response_generator.py` |

All four technical modules have been implemented and integrated.

Detailed individual ownership, registration numbers, commit references,
and video timestamps are documented in the assignment contribution matrix.

### Module 1 — Conversation and State Management

Responsible for:

- Rule-based natural-language processing.
- Conversion parameter extraction.
- Conversation context retention.
- Follow-up request handling.
- User correction handling.
- Session-specific state management.

### Module 2 — Currency Conversion Engine

Responsible for:

- Loading dated sample exchange rates.
- Retrieving direct and cross-currency exchange rates.
- Validating conversion parameters.
- Performing Decimal-based calculations.
- Rounding conversion results.
- Handling unavailable exchange rates.

### Module 3 — Streamlit UI and Application Integration

Responsible for:

- Interactive conversational user interface.
- Session initialization and management.
- Displaying conversation history.
- Displaying structured conversion results.
- Conversation reset functionality.
- Coordinating backend modules.
- Handling application-level errors.
- Integrating application dependencies and execution workflow.

### Module 4 — Clarification, Validation and Response Generation

Responsible for:

- Currency name clarification.
- Missing information identification.
- Amount and currency validation.
- Structured response generation.
- Negative and edge-case testing.
- Integration and regression testing.

---

## 7. Technology Stack

| Technology | Purpose | Justification |
|---|---|---|
| Python 3.14 | Application development | Readable and modular implementation |
| Streamlit 1.54.0 | Conversational UI | Rapid development of interactive Python applications |
| Rule-based NLP | Entity extraction | Deterministic and explainable processing |
| Python dictionaries | Session state | Lightweight context management |
| Decimal | Currency calculations | Reduces binary floating-point calculation errors |
| CSV | Exchange rate dataset | Simple and reproducible sample data storage |
| Pytest | Automated testing | Supports unit, integration and regression testing |
| uv | Dependency management | Reproducible environment and dependency resolution |
| Git and GitHub | Version control | Collaboration and individual contribution tracking |

### Design Approach

Phase I uses a deterministic, rule-based conversational architecture
rather than a hosted large language model.

This approach provides:

- Explainable conversational behaviour.
- Predictable conversion results.
- Low computational requirements.
- No external API dependency.
- Reproducible functional testing.
- Clear separation of technical responsibilities.

The primary trade-off is limited understanding of unrestricted
natural-language expressions compared with an LLM-based system.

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
|   |-- test_results.md
|   |-- regression_test_output.txt
|   |-- final_regression_test_output.txt
|
|-- screenshots/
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
    |-- test_conversation.py
    |-- test_currency_engine.py
    |-- test_integration.py
    |-- test_validation.py
```

---

## 9. Installation and Setup

### Prerequisites

- Git
- Python 3.14 or a uv-managed Python installation
- uv package manager
- Web browser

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
uv run python --version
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
and testing. They are not live or verified financial market rates
and must not be used for actual financial transactions.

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

Decimal arithmetic and ROUND_HALF_UP rounding are used to provide
consistent results rounded to two decimal places.

---

## 12. Conversational Use Cases

The following scenarios define expected Phase I behaviour.

Start a new conversation before each independent scenario.

### Use Case 1 — Standard Currency Conversion

```text
User: Convert 100 USD to INR.

Expected:
100 USD = 8575.00 INR
Rate Date: 2026-12-02
```

Success criteria:
The assistant extracts all required parameters and returns the
correct converted amount and applicable sample rate date.

### Use Case 2 — Multi-Turn Context Retention

```text
User: Convert 100 USD to INR.
Assistant: 100 USD = 8575.00 INR.

User: What about 250?
Expected: 250 USD = 21437.50 INR.
```

Success criteria:
The assistant retains the source and target currencies and updates
the conversion amount without requesting repeated information.

### Use Case 3 — User Correction

```text
User: Convert 100 USD to INR.
Assistant: 100 USD = 8575.00 INR.

User: Actually, make it 500.
Expected: 500 USD = 42875.00 INR.
```

Success criteria:
The assistant replaces the previous amount while preserving the
remaining conversion parameters.

### Use Case 4 — Missing Information

```text
User: Convert 100 USD.

Expected:
Assistant requests the target currency.

User: INR.

Expected:
100 USD = 8575.00 INR.
```

Success criteria:
The assistant identifies the missing parameter and completes the
conversion after receiving clarification.

### Use Case 5 — Ambiguous Currency Clarification

```text
User: Convert 100 dollars to rupees.

Expected:
Assistant requests clarification of the ambiguous dollar currency.

User: USD.

Expected:
100 USD = 8575.00 INR.
```

Success criteria:
The assistant does not silently assume an ambiguous currency and
completes the conversion after clarification.

### Additional Use Case — Historical Conversion

```text
User: Convert 100 USD to INR on 2026-12-01.

Expected:
100 USD = 8550.00 INR
Rate Date: 2026-12-01
```

Success criteria:
The assistant retrieves and applies the requested dated sample rate.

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

### Baseline Regression Test Results

| Test Module | Passed Tests |
|---|---:|
| Conversation and State Management | 14 |
| Currency Conversion Engine | 12 |
| Application Integration | 17 |
| Clarification and Validation | 45 |
| Total | 88 |

Baseline results:

```text
Total Tests: 88
Passed: 88
Failed: 0
Pass Rate: 100%
```

The baseline suite was successfully executed in the project
environment using Python 3.14 and Pytest 9.2.0.

The test count and results must be updated if additional regression
tests are introduced before the final submission.

### Evaluation Metrics

Functional test pass rate:

```text
Pass Rate = (Passed Tests / Executed Tests) x 100
```

Additional scenario-level evaluation criteria:

- Conversion calculation accuracy.
- Successful task completion.
- Context retention correctness.
- Correction handling correctness.
- Clarification effectiveness.
- Invalid input rejection.

The automated test pass rate measures the implemented test suite.
It does not establish unrestricted natural-language accuracy.

Detailed test results are maintained in:

```text
docs/test_results.md
```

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
| Unavailable sample rate date | Report that conversion cannot be completed |
| Separate user sessions | Maintain independent conversation state |
| New Conversation button | Clear the active conversation context |

---

## 15. Current Limitations

- Exchange rates are sample values rather than live market rates.
- Only nine currencies are supported by the current dataset.
- Historical rates are available for two sample dates.
- Rule-based language processing supports a limited range of expressions.
- Unrecognized messages and text-based reset requests require improved
  application-level intent handling.
- Unavailable exchange rate dates require clearer user-facing messages.
- Session state is maintained in memory rather than persistent storage.
- Conversion results are rounded to two decimal places for all currencies.
- The system does not include transaction fees or bank-specific rates.
- No actual currency exchange or financial transaction is performed.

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
- Enhanced evaluation using realistic conversation datasets.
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

---

## 18. Data Privacy and Responsible AI

- The project uses a local sample exchange rate dataset.
- No external financial transactions are executed.
- No external financial API credentials are required.
- Users should not enter sensitive personal or financial information.
- Sample conversion results are not financial advice.
- Conversation state is intended for temporary task completion.

Meaningful AI assistance used during development, documentation,
debugging, or testing must be disclosed in the technical report.

All team members are responsible for understanding, verifying,
and explaining their respective technical contributions.

---

## 19. Repository and Submission Evidence

GitHub Repository:

https://github.com/Khashif05293/currency-conversion-assistant

The final submission package will include:

- Executable source code.
- Dependency configuration files.
- Architecture diagrams.
- Automated test results.
- Conversation transcripts.
- Application execution screenshots.
- BITS Prayogshala verification evidence.
- Technical report.
- Individual contribution matrix.
- Microsoft Stream demonstration link.

The final Phase I repository snapshot will be identified using
the Git tag:

```text
assignment-1
```

The tag will be created after final implementation, testing,
and documentation verification.

---

## 20. References

1. BITS Pilani WILP — Conversational AI Assignment 1:
   Build and Evaluate a Task-Oriented Conversational AI System.

2. Python Documentation:
   https://docs.python.org/3/

3. Python Decimal Documentation:
   https://docs.python.org/3/library/decimal.html

4. Streamlit Documentation:
   https://docs.streamlit.io/

5. Pytest Documentation:
   https://docs.pytest.org/

6. uv Documentation:
   https://docs.astral.sh/uv/

7. Git Documentation:
   https://git-scm.com/doc

---

**Developed by Group 25**

BITS Pilani — Work Integrated Learning Programmes

Conversational AI — Assignment 1 — Phase I

