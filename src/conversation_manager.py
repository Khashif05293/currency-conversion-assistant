
"""
Conversation Manager
--------------------
Handles multi-turn conversation context, follow-ups,
corrections and conversation history.

Intent recognition and entity extraction are expected
to be provided by the NLU module.
"""

import re
from typing import Any

from src.state_manager import (
    get_state,
    update_state,
    reset_state,
    add_message,
)


CONTEXT_FIELDS = {
    "amount",
    "from_currency",
    "to_currency",
    "rate_date",
}


def get_conversation_context(session_id: str) -> dict[str, Any]:
    """Retrieve the current conversation context."""
    return get_state(session_id)


def process_followup(
    message: str,
    state: dict[str, Any]
) -> dict[str, Any]:
    """
    Identify a simple amount-only follow-up.

    Example:
        Previous context: 100 USD to INR
        User: What about 500?
        Result: {"amount": 500}
    """
    if not message or not message.strip():
        return {}

    text = message.strip().lower()

    patterns = [
        r"^what about\s+([\d,]+(?:\.\d+)?)\??$",
        r"^and\s+([\d,]+(?:\.\d+)?)\??$",
        r"^([\d,]+(?:\.\d+)?)$",
    ]

    for pattern in patterns:
        match = re.fullmatch(pattern, text)

        if match:
            amount = float(match.group(1).replace(",", ""))

            if amount > 0:
                return {"amount": amount}

    return {}


def handle_correction(
    entities: dict[str, Any],
    state: dict[str, Any]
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

    updates = {
        key: value
        for key, value in entities.items()
        if key in CONTEXT_FIELDS and value is not None
    }

    return {**state, **updates}


def process_message(
    message: str,
    session_id: str,
    entities: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Process a message and update the conversation context.

    The optional entities argument is expected to contain
    values extracted by the NLU module.
    """
    if not message or not message.strip():
        raise ValueError("Message cannot be empty.")

    current_state = get_state(session_id)

    if entities:
        updates = handle_correction(entities, current_state)
        updates = {
            key: value
            for key, value in updates.items()
            if key in CONTEXT_FIELDS and value is not None
        }
    else:
        updates = process_followup(message, current_state)

    updated_state = update_state(session_id, updates)

    add_message(session_id, "user", message)

    return {
        "session_id": session_id,
        "updated_fields": updates,
        "state": get_state(session_id),
    }


def record_assistant_response(
    session_id: str,
    response: str
) -> dict[str, Any]:
    """Store the assistant's response in conversation history."""
    return add_message(session_id, "assistant", response)


def start_new_conversation(session_id: str) -> dict[str, Any]:
    """Reset the conversation for a session."""
    return reset_state(session_id)
