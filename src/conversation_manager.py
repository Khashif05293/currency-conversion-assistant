
"""
Conversation Manager
====================

Manages multi-turn currency conversion conversations through
context retention, entity extraction, intent classification,
follow-up handling, corrections, and clarification tracking.

Responsibilities:
    - Extract conversion parameters from natural-language requests.
    - Accept pre-extracted entities from upstream components.
    - Normalize currency names, symbols, and conversion amounts.
    - Identify new requests, follow-ups, and corrections.
    - Preserve previously established conversation context.
    - Identify missing conversion parameters.
    - Generate clarification prompts.
    - Handle conversation reset requests.
    - Coordinate conversation and conversion history.
    - Return structured responses to downstream components.

Design principles:
    - Rule-based natural-language understanding.
    - Regular expression-based entity extraction.
    - Context-aware multi-turn conversation processing.
    - Separation of conversation management and business logic.
    - Session-specific state management.
    - Consistent structured response interfaces.

Session storage is delegated to the state manager. Currency
validation and exchange rate calculations are handled by the
dedicated validation and currency conversion components.

The module supports both direct natural-language processing
and integration with upstream entity extraction components.
"""


import re
from typing import Any

from src.state_manager import (
    add_message,
    clear_pending_field,
    get_state,
    reset_state,
    save_conversion,
    update_state,
)


CONTEXT_FIELDS = {
    "amount",
    "from_currency",
    "to_currency",
    "rate_date",
}

REQUIRED_FIELDS = ("amount", "from_currency", "to_currency")

_CURRENCY_ALIASES = {
    "$": "$",
    "dollar": "dollar",
    "dollars": "dollars",
    "usd": "USD",
    "₹": "INR",
    "rs": "INR",
    "inr": "INR",
    "rupee": "rupee",
    "rupees": "rupees",
    "€": "EUR",
    "eur": "EUR",
    "euro": "EUR",
    "euros": "EUR",
    "£": "GBP",
    "gbp": "GBP",
    "pound": "pound",
    "pounds": "pounds",
    "¥": "JPY",
    "jpy": "JPY",
    "yen": "JPY",
}

_NON_CURRENCY_WORDS = {
    "all", "and", "any", "are", "bad", "big", "but", "bye", "can", "day",
    "did", "end", "far", "few", "for", "get", "had", "has", "her", "hey",
    "him", "his", "how", "its", "let", "may", "new", "not", "now", "off",
    "old", "one", "our", "out", "own", "per", "pls", "plz", "put", "run",
    "say", "see", "set", "she", "six", "ten", "the", "too", "try", "two",
    "use", "was", "way", "who", "why", "yay", "yes", "you",
}

_RESET_PATTERN = re.compile(
    r"^(?:please\s+)?(?:"
    r"reset(?:\s+(?:conversation|session|chat|context))?|"
    r"clear(?:\s+(?:conversation|history|session|chat|context))?|"
    r"restart|"
    r"start\s+over|"
    r"(?:start\s+(?:a\s+)?)?new\s+conversation"
    r")$"
)


def _normalize_currency_token(token: str) -> str | None:
    """Normalize a currency symbol, common name, or 3-letter code."""
    if not isinstance(token, str):
        return None

    cleaned = token.strip().strip(".,?!:;\"'()")
    if not cleaned:
        return None

    lowered = cleaned.lower()
    if lowered in _CURRENCY_ALIASES:
        return _CURRENCY_ALIASES[lowered]

    if re.fullmatch(r"[A-Za-z]{3}", cleaned) and lowered not in _NON_CURRENCY_WORDS:
        return cleaned.upper()

    return None


def _extract_date_from_text(text: str) -> tuple[str | None, str]:
    """Extract an ISO date (YYYY-MM-DD) if present and return remaining text."""
    labeled_match = re.search(
        r"\b(?:on|for|date)\s+(\d{4}-\d{2}-\d{2})\b",
        text,
        flags=re.IGNORECASE,
    )
    if labeled_match:
        rate_date = labeled_match.group(1)
        remaining = (
            text[:labeled_match.start()] + " " + text[labeled_match.end():]
        ).strip()
        return rate_date, re.sub(r"\s+", " ", remaining)

    plain_match = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", text)
    if plain_match:
        rate_date = plain_match.group(1)
        remaining = (
            text[:plain_match.start()] + " " + text[plain_match.end():]
        ).strip()
        return rate_date, re.sub(r"\s+", " ", remaining)

    return None, text


def _normalize_entities(entities: dict[str, Any]) -> dict[str, Any]:
    """Normalize and filter valid non-None context entities."""
    if not isinstance(entities, dict):
        raise TypeError("Entities must be provided as a dictionary.")

    normalized: dict[str, Any] = {}
    for key in CONTEXT_FIELDS:
        if key not in entities or entities[key] is None:
            continue

        value = entities[key]
        if key == "amount":
            if isinstance(value, str):
                value = float(value.replace(",", "").strip())
            else:
                value = float(value)
            if value <= 0:
                raise ValueError("Amount must be greater than zero.")
            normalized["amount"] = value
        elif key in {"from_currency", "to_currency"}:
            code = _normalize_currency_token(str(value))
            normalized[key] = code if code else str(value).strip().upper()
        elif key == "rate_date":
            date_str = str(value).strip()
            if date_str:
                normalized["rate_date"] = date_str

    return normalized


def _detect_non_positive_amount(text: str) -> bool:
    """Return True if the message explicitly provides a zero or negative amount."""
    cleaned = text.strip().rstrip(".!?").strip()
    patterns = [
        r"^(?:what about|how about|and|try)\s+(-?\d[\d,]*(?:\.\d+)?)$",
        r"^(?:actually[,\s]+)?(?:make\s+(?:it|that)|change\s+(?:the\s+)?amount\s+to|"
        r"set\s+(?:the\s+)?amount\s+to|update\s+(?:the\s+)?amount\s+to)\s+(-?\d[\d,]*(?:\.\d+)?)$",
        r"^(-?\d[\d,]*(?:\.\d+)?)$",
        r"^(?:convert\s+)?(-?\d[\d,]*(?:\.\d+)?)\s*[A-Za-z$€£₹¥]{1,15}\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, cleaned, flags=re.IGNORECASE)
        if match:
            value = float(match.group(1).replace(",", ""))
            if value <= 0:
                return True
    return False


def _is_reset_request(message: str) -> bool:
    """Return True if the message asks to reset or start a new conversation."""
    cleaned = message.strip().rstrip(".!?").lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return bool(_RESET_PATTERN.fullmatch(cleaned))


def get_missing_fields(state: dict[str, Any]) -> list[str]:
    """Return required conversion fields that are currently missing."""
    return [field for field in REQUIRED_FIELDS if state.get(field) is None]


def get_conversation_context(session_id: str) -> dict[str, Any]:
    """Retrieve the current conversation context for a session."""
    return get_state(session_id)


def process_followup(
    message: str,
    state: dict[str, Any],
) -> dict[str, Any]:
    """
    Extract updated conversion fields from a user message or follow-up.

    Handles full conversion requests, amount-only follow-ups, target/source
    currency corrections, currency replacements ("Change USD to GBP"),
    partial requests with missing fields, and answers to pending clarification.
    """
    if not message or not message.strip():
        return {}

    raw_text = re.sub(r"\s+", " ", message.strip()).rstrip(".!?").strip()
    rate_date, text = _extract_date_from_text(raw_text)
    text = text.rstrip(".!?").strip()
    updates: dict[str, Any] = {}
    if rate_date:
        updates["rate_date"] = rate_date

    if not text:
        return updates

    lowered = text.lower()

    # 1. Explicit target currency updates ("Change the target currency to EUR")
    target_patterns = [
        r"^(?:please\s+)?(?:change|update|set|switch|make)\s+(?:the\s+)?(?:target|to|destination)\s+(?:currency\s+)?(?:from\s+[A-Za-z$€£₹¥]{1,15}\s+)?(?:to\s+)?([A-Za-z$€£₹¥]{1,15})(?:\s+(?:instead|please))?$",
        r"^(?:target|destination)\s+(?:currency\s+)?(?:is|:|=|to)?\s*([A-Za-z$€£₹¥]{1,15})$",
        r"^(?:convert\s+)?(?:to|into|in)\s+([A-Za-z$€£₹¥]{1,15})(?:\s+(?:instead|please))?$",
    ]
    for pattern in target_patterns:
        match = re.fullmatch(pattern, lowered)
        if match:
            code = _normalize_currency_token(match.group(1))
            if code:
                updates["to_currency"] = code
                return updates

    # 2. Explicit source currency updates ("Change the source currency to GBP")
    source_patterns = [
        r"^(?:please\s+)?(?:change|update|set|switch|make)\s+(?:the\s+)?(?:source|from|base)\s+(?:currency\s+)?(?:from\s+[A-Za-z$€£₹¥]{1,15}\s+)?(?:to\s+)?([A-Za-z$€£₹¥]{1,15})(?:\s+(?:instead|please))?$",
        r"^(?:source|from|base)\s+(?:currency\s+)?(?:is|:|=|to)?\s*([A-Za-z$€£₹¥]{1,15})$",
        r"^from\s+([A-Za-z$€£₹¥]{1,15})(?:\s+(?:instead|please))?$",
    ]
    for pattern in source_patterns:
        match = re.fullmatch(pattern, lowered)
        if match:
            code = _normalize_currency_token(match.group(1))
            if code:
                updates["from_currency"] = code
                return updates

    # 3. Contextual currency replacement ("Change USD to GBP" / "Switch INR to EUR")
    replace_match = re.fullmatch(
        r"^(?:please\s+)?(?:change|replace|switch|swap)\s+(?:the\s+)?([A-Za-z$€£₹¥]{1,15})\s+(?:to|with|for|into)\s+([A-Za-z$€£₹¥]{1,15})(?:\s+instead)?$",
        lowered,
    )
    if replace_match:
        old_code = _normalize_currency_token(replace_match.group(1))
        new_code = _normalize_currency_token(replace_match.group(2))
        if old_code and new_code:
            if old_code == state.get("from_currency"):
                updates["from_currency"] = new_code
            elif old_code == state.get("to_currency"):
                updates["to_currency"] = new_code
            else:
                updates["from_currency"] = old_code
                updates["to_currency"] = new_code
            return updates

    # 4. Amount-only follow-ups & amount corrections ("What about 250?", "Actually, make it 500.")
    amount_patterns = [
        r"^(?:actually[,\s]+)?(?:make\s+(?:it|that|the\s+amount)|(?:change|set|update)\s+(?:the\s+)?amount\s+to|amount\s*(?:is|:|=|to))\s+(\d[\d,]*(?:\.\d+)?)$",
        r"^(?:actually|instead)[,\s]+(\d[\d,]*(?:\.\d+)?)$",
        r"^(?:what\s+about|how\s+about|and|try|convert)\s+(\d[\d,]*(?:\.\d+)?)(?:\s+instead)?$",
        r"^(\d[\d,]*(?:\.\d+)?)$",
    ]
    for pattern in amount_patterns:
        match = re.fullmatch(pattern, lowered)
        if match:
            amount = float(match.group(1).replace(",", ""))
            if amount > 0:
                updates["amount"] = amount
                return updates
            return {}

    # 5. Full conversion: "<amount> <from_currency> to <to_currency>"
    full_match = re.fullmatch(
        r"^(?:(?:please\s+)?convert|what\s+is|how\s+much\s+is|what\s+about|how\s+about|try|(?:actually[,\s]+)?make\s+it)?\s*"
        r"(\d[\d,]*(?:\.\d+)?)\s*([A-Za-z$€£₹¥]{1,15})\s+(?:to|in|into|->)\s+([A-Za-z$€£₹¥]{1,15})$",
        lowered,
    )
    if full_match:
        amount = float(full_match.group(1).replace(",", ""))
        from_code = _normalize_currency_token(full_match.group(2))
        to_code = _normalize_currency_token(full_match.group(3))
        if amount > 0 and from_code and to_code:
            updates.update({
                "amount": amount,
                "from_currency": from_code,
                "to_currency": to_code,
            })
            return updates

    # 6. Currency pair without amount: "Convert USD to INR" / "USD to INR"
    pair_match = re.fullmatch(
        r"^(?:(?:please\s+)?convert|what\s+is|how\s+much\s+is|what\s+about|how\s+about)?\s*"
        r"([A-Za-z$€£₹¥]{1,15})\s+(?:to|in|into|->)\s+([A-Za-z$€£₹¥]{1,15})$",
        lowered,
    )
    if pair_match:
        from_code = _normalize_currency_token(pair_match.group(1))
        to_code = _normalize_currency_token(pair_match.group(2))
        if from_code and to_code:
            updates.update({
                "from_currency": from_code,
                "to_currency": to_code,
            })
            return updates

    # 7. Amount + single currency: "Convert 100 USD" / "What about 250 GBP" / "100 USD"
    partial_match = re.fullmatch(
        r"^(?:(?:please\s+)?convert|what\s+is|how\s+much\s+is|what\s+about|how\s+about|try|(?:actually[,\s]+)?make\s+it)?\s*"
        r"(\d[\d,]*(?:\.\d+)?)\s*([A-Za-z$€£₹¥]{1,15})(?:\s+instead)?$",
        lowered,
    )
    if partial_match:
        amount = float(partial_match.group(1).replace(",", ""))
        code = _normalize_currency_token(partial_match.group(2))
        if amount > 0 and code:
            updates.update({
                "amount": amount,
                "from_currency": code,
            })
            return updates

    # 8. Casual single-currency correction or answer to pending clarification
    pending_field = state.get("pending_field")
    currency_followup_match = re.fullmatch(
        r"^(?:(?:actually[,\s]+)?(?:make\s+it|use|switch\s+to|change\s+to|try|it\s+is|it's)\s+)?([A-Za-z$€£₹¥]{1,15})(?:\s+(?:instead|please))?$",
        lowered,
    )
    if currency_followup_match:
        code = _normalize_currency_token(currency_followup_match.group(1))
        if code:
            if pending_field == "from_currency":
                updates["from_currency"] = code
                return updates
            if pending_field == "to_currency" or (
                state.get("from_currency") is not None
                and state.get("amount") is not None
            ):
                updates["to_currency"] = code
                return updates

    return updates


def handle_correction(
    entities: dict[str, Any],
    state: dict[str, Any],
) -> dict[str, Any]:
    """
    Apply corrected entities while retaining unchanged context.

    Example:
        Existing context: 500 USD to INR
        Extracted correction: {"to_currency": "EUR"}
        Updated context: 500 USD to EUR
    """
    if not isinstance(entities, dict):
        raise TypeError("Entities must be provided as a dictionary.")

    updates = _normalize_entities(entities)
    return {**state, **updates}


def _infer_intent(
    updates: dict[str, Any],
    previous_state: dict[str, Any],
) -> str:
    """Classify the conversational turn for downstream controller/clarification."""
    if not updates:
        return "unknown"

    if previous_state.get("pending_field") in updates:
        return "clarification_response"

    had_context = any(
        previous_state.get(field) is not None for field in REQUIRED_FIELDS
    )
    if not had_context:
        return "new_conversion"

    if set(updates.keys()) >= set(REQUIRED_FIELDS):
        return "new_conversion"

    if updates.keys() <= {"amount"}:
        return "followup"

    return "correction"


def _build_clarification_prompt(
    missing_fields: list[str],
    state: dict[str, Any],
) -> str:
    """Build a concise prompt asking for the next missing field."""
    pending = missing_fields[0]
    if pending == "to_currency":
        if state.get("amount") is not None and state.get("from_currency"):
            return (
                f"Which target currency would you like to convert "
                f"{state['amount']:g} {state['from_currency']} to?"
            )
        return "Which target currency would you like to convert to?"

    if pending == "from_currency":
        return "Which source currency would you like to convert from?"

    return "What amount would you like to convert?"


def _build_response(
    *,
    status: str,
    message: str,
    session_id: str,
    updated_fields: dict[str, Any],
    state: dict[str, Any],
    intent: str,
    ready_for_conversion: bool,
    error: str | None = None,
    reset: bool = False,
) -> dict[str, Any]:
    """Build a structured response compatible with controller and clarification modules."""
    missing_fields = get_missing_fields(state)
    data = {
        "session_id": session_id,
        "intent": intent,
        "amount": state.get("amount"),
        "from_currency": state.get("from_currency"),
        "to_currency": state.get("to_currency"),
        "rate_date": state.get("rate_date"),
        "pending_field": state.get("pending_field"),
        "missing_fields": missing_fields,
        "ready_for_conversion": ready_for_conversion,
        "updated_fields": updated_fields,
        "last_result": state.get("last_result"),
    }
    if reset:
        data["reset"] = True

    return {
        "status": status,
        "message": message,
        "data": data,
        "error": error,
        "session_id": session_id,
        "updated_fields": updated_fields,
        "state": state,
    }


def process_message(
    message: str,
    session_id: str,
    entities: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Process a user message, update conversation state, and return structured context.

    The optional ``entities`` argument can supply values already extracted by
    an upstream NLU module. When omitted or empty, natural-language parsing is
    used to handle conversions, follow-ups, corrections, clarifications, and resets.
    """
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty.")

    current_state = get_state(session_id)

    # Check reset intent first (via entities or natural language)
    if (isinstance(entities, dict) and entities.get("intent") == "reset") or _is_reset_request(message):
        cleared_state = reset_state(session_id)
        return _build_response(
            status="awaiting_input",
            message="Conversation has been reset. Please enter a new conversion request.",
            session_id=session_id,
            updated_fields={},
            state=cleared_state,
            intent="reset",
            ready_for_conversion=False,
            reset=True,
        )

    # Extract and normalize updates from entities or message text
    try:
        if entities is not None:
            normalized_entities = _normalize_entities(entities)
            updates = (
                normalized_entities
                if normalized_entities
                else process_followup(message, current_state)
            )
        else:
            if _detect_non_positive_amount(message.strip()):
                raise ValueError("Amount must be greater than zero.")
            updates = process_followup(message, current_state)
    except ValueError as exc:
        add_message(session_id, "user", message)
        latest_state = get_state(session_id)
        return _build_response(
            status="error",
            message=str(exc),
            session_id=session_id,
            updated_fields={},
            state=latest_state,
            intent="error",
            ready_for_conversion=False,
            error=str(exc),
        )

    intent = _infer_intent(updates, current_state)

    if updates:
        updated_state = update_state(session_id, updates)
    else:
        updated_state = current_state

    missing_fields = get_missing_fields(updated_state)
    has_any_context = any(
        updated_state.get(field) is not None for field in REQUIRED_FIELDS
    )

    if not missing_fields:
        if updated_state.get("pending_field") is not None:
            updated_state = clear_pending_field(session_id)
        add_message(session_id, "user", message)
        final_state = get_state(session_id)

        if updates:
            return _build_response(
                status="success",
                message="Conversion details are ready.",
                session_id=session_id,
                updated_fields=updates,
                state=final_state,
                intent=intent,
                ready_for_conversion=True,
            )

        return _build_response(
            status="clarification",
            message="I could not understand that update. You can enter a new amount, change a currency, or say reset.",
            session_id=session_id,
            updated_fields={},
            state=final_state,
            intent="unknown",
            ready_for_conversion=False,
        )

    # Some required fields are still missing
    add_message(session_id, "user", message)

    if has_any_context or current_state.get("pending_field") is not None:
        pending = missing_fields[0]
        updated_state = update_state(session_id, {"pending_field": pending})
        prompt = _build_clarification_prompt(missing_fields, updated_state)
        return _build_response(
            status="clarification",
            message=prompt,
            session_id=session_id,
            updated_fields=updates,
            state=updated_state,
            intent=intent,
            ready_for_conversion=False,
        )

    final_state = get_state(session_id)
    return _build_response(
        status="awaiting_input",
        message="Please enter a conversion request (for example: Convert 100 USD to INR).",
        session_id=session_id,
        updated_fields=updates,
        state=final_state,
        intent="unknown",
        ready_for_conversion=False,
    )


def record_conversion(
    session_id: str,
    result: dict[str, Any],
) -> dict[str, Any]:
    """Save a successful conversion result in the session state and history."""
    return save_conversion(session_id, result)


def record_assistant_response(
    session_id: str,
    response: str,
) -> dict[str, Any]:
    """Store the assistant's response in conversation history."""
    return add_message(session_id, "assistant", response)


def start_new_conversation(session_id: str) -> dict[str, Any]:
    """Reset the conversation state and history for a session."""
    return reset_state(session_id)
