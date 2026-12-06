"""
State Manager
-------------
Maintains conversation state and history for individual sessions.
"""

from copy import deepcopy
from typing import Any


_DEFAULT_STATE: dict[str, Any] = {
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


def _validate_session_id(session_id: str) -> str:
    """Validate and normalize a session identifier."""
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("Session ID cannot be empty.")
    return session_id.strip()


def session_exists(session_id: str) -> bool:
    """Return True if a session already exists in the session store."""
    normalized_id = _validate_session_id(session_id)
    return normalized_id in _SESSION_STORE


def get_state(session_id: str) -> dict[str, Any]:
    """Return a deep copy of the current state for a session."""
    normalized_id = _validate_session_id(session_id)

    if normalized_id not in _SESSION_STORE:
        _SESSION_STORE[normalized_id] = deepcopy(_DEFAULT_STATE)

    return deepcopy(_SESSION_STORE[normalized_id])


def update_state(
    session_id: str,
    updates: dict[str, Any],
    allow_none_fields: set[str] | frozenset[str] | None = None,
) -> dict[str, Any]:
    """
    Update selected fields in a session's conversation state.

    By default, keys with a ``None`` value are ignored so previously stored
    values are never accidentally overwritten with ``None``. Pass field names
    in ``allow_none_fields`` (or use ``clear_pending_field``) when clearing a
    field intentionally.
    """
    normalized_id = _validate_session_id(session_id)

    if not isinstance(updates, dict):
        raise TypeError("Updates must be provided as a dictionary.")

    current_state = get_state(normalized_id)
    allowed_none = allow_none_fields or set()

    for key, value in updates.items():
        if key not in _DEFAULT_STATE:
            raise KeyError(f"Unsupported state field: {key}")

        if value is None and key not in allowed_none:
            continue

        current_state[key] = deepcopy(value)

    _SESSION_STORE[normalized_id] = current_state
    return deepcopy(current_state)


def clear_pending_field(session_id: str) -> dict[str, Any]:
    """Clear the pending clarification field for a session."""
    return update_state(
        session_id,
        {"pending_field": None},
        allow_none_fields={"pending_field"},
    )


def reset_state(session_id: str) -> dict[str, Any]:
    """Clear the conversation state and history for a session."""
    normalized_id = _validate_session_id(session_id)

    _SESSION_STORE[normalized_id] = deepcopy(_DEFAULT_STATE)
    return get_state(normalized_id)


def save_conversion(
    session_id: str,
    result: dict[str, Any],
) -> dict[str, Any]:
    """Save a completed conversion result in the session history."""
    normalized_id = _validate_session_id(session_id)

    if not isinstance(result, dict):
        raise TypeError("Conversion result must be a dictionary.")

    state = get_state(normalized_id)
    stored_result = deepcopy(result)
    state["last_result"] = stored_result
    state["conversion_history"].append(deepcopy(stored_result))

    _SESSION_STORE[normalized_id] = state
    return deepcopy(state)


def add_message(
    session_id: str,
    role: str,
    message: str,
) -> dict[str, Any]:
    """Append a user or assistant message to conversation history."""
    normalized_id = _validate_session_id(session_id)

    if role not in {"user", "assistant"}:
        raise ValueError("Role must be 'user' or 'assistant'.")

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty.")

    state = get_state(normalized_id)
    state["conversation_history"].append({
        "role": role,
        "message": message.strip(),
    })

    _SESSION_STORE[normalized_id] = state
    return deepcopy(state)


def get_last_conversion(session_id: str) -> dict[str, Any] | None:
    """Retrieve the most recent successful conversion result for a session."""
    state = get_state(session_id)
    return deepcopy(state["last_result"])


def get_conversion_history(session_id: str) -> list[dict[str, Any]]:
    """Retrieve all saved conversion results for a session."""
    state = get_state(session_id)
    return deepcopy(state["conversion_history"])


def get_conversation_history(session_id: str) -> list[dict[str, str]]:
    """Retrieve the ordered message history for a session."""
    state = get_state(session_id)
    return deepcopy(state["conversation_history"])



def get_last_conversion(session_id: str) -> dict[str, Any] | None:
    """Retrieve the most recent successful conversion result for a session."""
    state = get_state(session_id)
    return deepcopy(state["last_result"])


def get_conversion_history(session_id: str) -> list[dict[str, Any]]:
    """Retrieve all saved conversion results for a session."""
    state = get_state(session_id)
    return deepcopy(state["conversion_history"])


def get_conversation_history(session_id: str) -> list[dict[str, str]]:
    """Retrieve the ordered message history for a session."""
    state = get_state(session_id)
    return deepcopy(state["conversation_history"])