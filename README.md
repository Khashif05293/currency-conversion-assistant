
# Currency Conversion Assistant

**BITS Pilani | Work Integrated Learning Programmes (WILP)**

| Project Information | Details |
|---|---|
| Course | Conversational AI |
| Course Code | AIMLCZG521 |
| Assignment | Assignment 1 |
| Phase | Phase I: Core Implementation |
| Group | 25 |
| Domain | Finance |
| Version | 0.1.0 |

## 1. Project Overview

The Currency Conversion Assistant is a task-oriented conversational application that enables users to perform currency conversions through natural-language interactions.

The application supports multi-turn conversations, context retention, amount corrections, missing-information clarification and ambiguous currency resolution.

It uses a Streamlit interface and a modular Python backend with dated sample exchange rates. The application operates without external financial APIs or API credentials.

## 2. Features

- Natural-language currency conversion.
- Multi-turn conversation and context retention.
- Follow-up requests and amount corrections.
- Missing-information clarification.
- Ambiguous currency name resolution.
- Direct and cross-currency conversions.
- Historical exchange rate selection.
- Input validation and structured error handling.
- Session-specific conversation history.
- Conversation reset and independent sessions.
- Interactive conversion result cards displaying the amount, exchange rate and rate date.

## 3. Technology Stack

| Technology | Version / Type |
|---|---|
| Python | 3.14.10 |
| Streamlit | 1.54.0 |
| Pytest | 9.2.0 |
| uv | 0.13.13 |
| Natural-language processing | Rule-based processing |
| Currency arithmetic | Python Decimal |
| Exchange rate storage | CSV |
| Conversation state | In-memory dictionaries |
| Version control | Git and GitHub |

The listed software versions correspond to the verified local development environment. Project dependencies are managed through `pyproject.toml` and `uv.lock`.

## 4. System Architecture

The application follows a modular architecture that separates the user interface, application orchestration, conversation management, validation, currency calculations and data access.

![System Architecture](docs/architecture.png)

The application controller coordinates the backend modules and returns structured responses to the Streamlit interface.

The detailed component architecture is available [here](docs/component_architecture.png).

## 5. Project Structure

```text
currency-conversion-assistant/
├── app.py
├── README.md
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── .python-version
├── .gitignore
├── .env.example
├── data/
│   └── exchange_rates.csv
├── src/
│   ├── __init__.py
│   ├── application_controller.py
│   ├── conversation_manager.py
│   ├── state_manager.py
│   ├── currency_engine.py
│   ├── rate_repository.py
│   ├── clarification.py
│   ├── validators.py
│   ├── response_generator.py
│   └── currency_conversion_assistant/
│       └── __init__.py
├── tests/
│   ├── test_application_controller.py
│   ├── test_conversation.py
│   ├── test_currency_engine.py
│   ├── test_integration.py
│   └── test_validation.py
├── docs/
│   ├── architecture.png
│   ├── component_architecture.png
│   ├── test_results.md
│   ├── regression_test_output.txt
│   └── final_regression_test_output.txt
└── screenshots/
```

## 6. Installation and Setup

### Prerequisites

- Git
- uv package manager
- Python 3.14
- Web browser

An internet connection is required for repository cloning and initial dependency installation.

No external API keys or environment variables are required.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Khashif05293/currency-conversion-assistant.git
cd currency-conversion-assistant
```

Repository access is required.

### Step 2: Install uv

For macOS users with Homebrew:

```bash
brew install uv
```

For other operating systems, follow the official installation instructions:

https://docs.astral.sh/uv/getting-started/installation/

Verify the installation:

```bash
uv --version
```

### Step 3: Install Python

```bash
uv python install 3.14
```

### Step 4: Install Project Dependencies

```bash
uv sync --locked
```

This command creates the project virtual environment and installs the dependencies specified in the committed lock file, including the testing dependencies.

### Step 5: Launch the Application

```bash
uv run streamlit run app.py
```

Open the local URL displayed in the terminal.

The default application URL is:

```text
http://localhost:8501
```

If the default port is occupied, Streamlit may select another available port.

To stop the application, press `Ctrl+C` in the terminal.

## 7. Application Usage

Enter a currency conversion request in the chat interface. The assistant extracts the conversion parameters, requests clarification when necessary and displays the conversion result.

Use the **New Conversation** button to start an independent conversation.

### Example Conversations

Start a new conversation before each independent scenario. Follow-up messages within a scenario should be entered in the same conversation.

| Scenario | User Input | Expected Behaviour |
|---|---|---|
| Standard conversion | `Convert 100 USD to INR` | 8,575.00 INR |
| Context retention | `What about 250?` | 21,437.50 INR after the standard conversion |
| Amount correction | `Actually make it 500` | 42,875.00 INR using the existing currency pair |
| Missing information | `Convert 100 USD` followed by `INR` | Requests the target currency and completes the conversion |
| Ambiguous currency | `Convert 100 dollars to INR` followed by `USD` | Requests currency clarification and completes the conversion |
| Historical conversion | `Convert 100 USD to INR on 2026-12-01` | 8,550.00 INR |
| Cross-currency conversion | `Convert 50 EUR to GBP` | 43.68 GBP in a fresh conversation |
| Invalid amount | `Convert -100 USD to INR` | Returns a validation error |
| Unavailable date | `Convert 100 USD to INR on 2025-01-01` | Reports unavailable exchange rates |
| Unsupported request | `Please tell me a joke` | Returns an appropriate fallback response |
| Conversation reset | `Reset` | Clears the previous conversation context |

The conversion results depend on the applicable sample exchange rate date.

## 8. Supported Currencies and Exchange Rate Data

| Code | Currency |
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

The exchange rate dataset is stored in:

```text
data/exchange_rates.csv
```

The dataset contains 18 sample exchange rate records covering nine currencies and two dates:

- 2026-12-01
- 2026-12-02

USD is used as the reference currency.

When no date is specified and no previously selected date applies, the assistant uses the latest available sample exchange rate date.

Currency calculations use Decimal arithmetic and ROUND_HALF_UP rounding to two decimal places.

**Disclaimer:** The exchange rates are sample values intended for academic development and testing. They are not live financial market rates and must not be used for actual financial transactions.

## 9. Automated Testing

The application uses Pytest for unit, validation, integration and regression testing.

### Run the Complete Test Suite

```bash
uv run pytest -v
```

For a concise test summary:

```bash
uv run pytest -q
```

### Run Individual Test Modules

```bash
uv run pytest tests/test_application_controller.py -v
uv run pytest tests/test_conversation.py -v
uv run pytest tests/test_currency_engine.py -v
uv run pytest tests/test_integration.py -v
uv run pytest tests/test_validation.py -v
```

### Regression Test Results

| Test Module | Passed | Failed |
|---|---:|---:|
| Application Controller | 13 | 0 |
| Conversation and State Management | 14 | 0 |
| Currency Conversion Engine | 12 | 0 |
| Application Integration | 17 | 0 |
| Clarification and Validation | 45 | 0 |
| **Total** | **101** | **0** |

Recorded local regression result:

```text
101 passed in 0.08s
```

The automated regression suite achieved a 100% pass rate. Execution time may vary depending on the environment.

Detailed test documentation and execution logs are available in:

- [Test Results](docs/test_results.md)
- [Baseline Regression Output](docs/regression_test_output.txt)
- [Final Regression Output](docs/final_regression_test_output.txt)

## 10. Current Limitations

- The application uses dated sample exchange rates rather than live market rates.
- Currency and historical date coverage is limited to the available dataset.
- Rule-based language processing supports a limited range of conversational expressions.
- Conversation state is stored in memory and is not retained after an application restart.
- Conversion results are rounded to two decimal places for all supported currencies.
- Transaction fees and bank-specific exchange rates are not included.
- The application does not perform actual financial transactions.

Detailed evaluation results, identified limitations and proposed Phase II improvements are documented in the technical report.

## 11. Documentation

Additional project documentation and execution evidence are available in the following locations:

| Resource | Location |
|---|---|
| System Architecture | [Architecture Diagram](docs/architecture.png) |
| Component Architecture | [Component Diagram](docs/component_architecture.png) |
| Test Documentation | [Test Results](docs/test_results.md) |
| Regression Evidence | [Final Test Output](docs/final_regression_test_output.txt) |
| Application Screenshots | [Screenshots](screenshots/) |
| Exchange Rate Dataset | [Sample Data](data/exchange_rates.csv) |
| Automated Tests | [Tests](tests/) |
| Dependency Configuration | [pyproject.toml](pyproject.toml) |
| Dependency Lock File | [uv.lock](uv.lock) |

The technical report contains the detailed problem definition, system design, conversational transcripts, evaluation results, institutional laboratory evidence and individual contribution documentation.

## 12. AI Assistance Disclosure

Generative AI tools, including ChatGPT, were used to assist with implementation planning, code review, debugging, test preparation and technical documentation.

The implementation was reviewed and evaluated through automated testing and representative application execution.

The application itself uses deterministic, rule-based conversation processing and does not require a large language model or an external generative AI service during execution.

---

**Developed by Group 25**

BITS Pilani | Work Integrated Learning Programmes

Conversational AI | Assignment 1 | Phase I
