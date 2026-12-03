
"""
State Manager
-------------
Maintains conversation state and history for individual sessions.
"""

from copy import deepcopy
from typing import Any


_DEFAULT_STATE = {
    "amount": None,
    "from_currency": None,
    "to_currency": None,
    "rate_date": None,
    "last_result": None,
    "pending_field": None,
    "conversation_history": [],
    "conversion_history": [],
}

# In-memory storage for active conversation sessions.
_SESSION_STORE: dict[str, dict[str, Any]] = {}


def get_state(session_id: str) -> dict[str, Any]:
    """Return the current state for a session."""
    if not session_id:
        raise ValueError("Session ID cannot be empty.")

    if session_id not in _SESSION_STORE:
        _SESSION_STORE[session_id] = deepcopy(_DEFAULT_STATE)

    return deepcopy(_SESSION_STORE[session_id])


def update_state(
    session_id: str,
    updates: dict[str, Any]
) -> dict[str, Any]:
    """Update selected fields in a session's conversation state."""
    if not session_id:
        raise ValueError("Session ID cannot be empty.")

    if not isinstance(updates, dict):
        raise TypeError("Updates must be provided as a dictionary.")

    current_state = get_state(session_id)

    for key, value in updates.items():
        if key not in _DEFAULT_STATE:
            raise KeyError(f"Unsupported state field: {key}")

        current_state[key] = deepcopy(value)

    _SESSION_STORE[session_id] = current_state
    return deepcopy(current_state)


def reset_state(session_id: str) -> dict[str, Any]:
    """Clear the conversation state for a session."""
    if not session_id:
        raise ValueError("Session ID cannot be empty.")

    _SESSION_STORE[session_id] = deepcopy(_DEFAULT_STATE)
    return get_state(session_id)


def save_conversion(
    session_id: str,
    result: dict[str, Any]
) -> dict[str, Any]:
    """Save a completed conversion in the session history."""
    if not isinstance(result, dict):
        raise TypeError("Conversion result must be a dictionary.")

    state = get_state(session_id)
    state["last_result"] = deepcopy(result)
    state["conversion_history"].append(deepcopy(result))

    _SESSION_STORE[session_id] = state
    return deepcopy(state)


def add_message(
    session_id: str,
    role: str,
    message: str
) -> dict[str, Any]:
    """Append a user or assistant message to conversation history."""
    if role not in {"user", "assistant"}:
        raise ValueError("Role must be 'user' or 'assistant'.")

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty.")

    state = get_state(session_id)
    state["conversation_history"].append({
        "role": role,
        "message": message.strip(),
    })

    _SESSION_STORE[session_id] = state
    return deepcopy(state)