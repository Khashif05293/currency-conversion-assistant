# Currency Conversion Assistant

**Group 25 — BITS WILP Conversational AI (Assignment 1)**

A multi-turn conversational currency conversion assistant that retains session context across follow-up queries, supports mid-conversation corrections, tracks missing parameters for clarification, and isolates conversation state per session.

---

## Architecture & Module Status

Planned end-to-end processing flow:

```text
User Message
   → Application Controller (src/application_controller.py)
   → Conversation Manager & State Manager (src/conversation_manager.py, src/state_manager.py)
   → Clarification & Validation (src/clarification.py, src/validators.py)
   → Currency Conversion Engine (src/currency_engine.py, src/rate_repository.py)
   → Response Generator (src/response_generator.py)
   → User (app.py)
```

### Current Repository Status

| Module | Files | Status |
| :--- | :--- | :--- |
| **Module 1: Conversation & State Management** | `src/conversation_manager.py`, `src/state_manager.py`, `tests/test_conversation.py` | Implemented & tested |
| **Other Modules (Members 2, 3, 4 & UI)** | `app.py`, `src/application_controller.py`, `src/clarification.py`, `src/validators.py`, `src/currency_engine.py`, `src/rate_repository.py`, `src/response_generator.py`, `data/exchange_rates.csv` | Placeholder files awaiting integration |

---

## Project Structure

```text
currency-conversion-assistant/
├── app.py
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── data/
│   └── exchange_rates.csv
├── docs/
│   ├── architecture.png
│   └── test_results.md
├── src/
│   ├── __init__.py
│   ├── application_controller.py
│   ├── clarification.py
│   ├── conversation_manager.py
│   ├── currency_engine.py
│   ├── rate_repository.py
│   ├── response_generator.py
│   ├── state_manager.py
│   └── validators.py
└── tests/
    ├── test_conversation.py
    ├── test_currency_engine.py
    ├── test_integration.py
    └── test_validation.py
```

---

## Setup & Installation

This project uses Python `>=3.14` and [`uv`](https://docs.astral.sh/uv/) for dependency management.

```zsh
# Sync the virtual environment and dev dependencies (including pytest)
uv sync --dev
```

---

## Module 1: Conversation Manager & State Memory

### State Schema (`src/state_manager.py`)

Each session is isolated in `_SESSION_STORE` by `session_id` and deep-copied on every read/write so callers cannot mutate internal state by reference:

- `amount`: Conversion amount (`float | None`)
- `from_currency`: Source currency code (`str | None`)
- `to_currency`: Target currency code (`str | None`)
- `rate_date`: Optional exchange-rate date (`str | None`, `YYYY-MM-DD`)
- `last_result`: Most recent saved conversion result (`dict | None`)
- `pending_field`: Field currently awaiting user clarification (`str | None`)
- `conversation_history`: Ordered list of `{"role": "user" | "assistant", "message": str}` entries
- `conversion_history`: Ordered list of completed conversion result dictionaries

Key functions:
- `get_state(session_id)`
- `update_state(session_id, updates, allow_none_fields=None)` (ignores `None` values by default to prevent accidental overwrites)
- `clear_pending_field(session_id)`
- `reset_state(session_id)`
- `save_conversion(session_id, result)`
- `add_message(session_id, role, message)`
- `get_last_conversion(session_id)`, `get_conversion_history(session_id)`, `get_conversation_history(session_id)`

### Conversation Flow (`src/conversation_manager.py`)

`process_message(message, session_id, entities=None)` accepts either pre-extracted NLU `entities` or raw natural-language user messages, updates session state, tracks missing required fields (`amount`, `from_currency`, `to_currency`), and returns a structured payload:

```python
{
    "status": "success" | "clarification" | "awaiting_input" | "error",
    "message": "...",
    "data": {
        "session_id": "...",
        "intent": "new_conversion" | "followup" | "correction" | "clarification_response" | "reset" | "unknown" | "error",
        "amount": 100.0,
        "from_currency": "USD",
        "to_currency": "INR",
        "rate_date": None,
        "pending_field": None,
        "missing_fields": [],
        "ready_for_conversion": True,
        "updated_fields": {...},
        "last_result": {...},
    },
    "error": None,
    "session_id": "...",
    "updated_fields": {...},
    "state": {...},
}
```

Supported conversational scenarios:
1. **Normal conversion:** `"Convert 100 USD to INR."`
2. **Amount-only follow-up:** `"What about 250?"` (retains `USD` and `INR`)
3. **Target currency change:** `"Change the target currency to EUR."`
4. **Source currency replacement:** `"Change USD to GBP."`
5. **Amount correction:** `"Actually, make it 500."`
6. **Missing information & clarification:** `"Convert 100 USD."` → sets `pending_field="to_currency"` → `"INR"` completes the request
7. **Session isolation:** Separate `session_id` values maintain independent state
8. **Conversation reset:** `"Reset"` / `"Start over"` or `start_new_conversation(session_id)` clears state and history

---

## Running Tests

Run Module 1 automated tests (14 test cases in `tests/test_conversation.py`):

```zsh
uv run pytest tests/test_conversation.py -v
```

Or using Python's built-in `unittest`:

```zsh
python3 -m unittest tests/test_conversation.py -v
```
