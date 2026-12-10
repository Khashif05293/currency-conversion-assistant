
"""
Conversation State Manager
==========================

Manages conversation state, message history, and conversion
history for independently identified application sessions.

The state manager enables multi-turn conversations by preserving
previously supplied conversion parameters and tracking missing
information during clarification.

Responsibilities:
    - Initialize and maintain session-specific conversation state.
    - Preserve conversion parameters across conversation turns.
    - Track pending clarification requirements.
    - Store successful conversion results.
    - Maintain ordered conversation and conversion histories.
    - Reset conversation state when requested.
    - Prevent unintended modification of internally stored data.

Design principles:
    - Session-based isolation of conversation data.
    - Centralized state management.
    - Defensive copying to protect internal state.
    - Selective state updates to preserve conversation context.
    - Consistent validation of session identifiers.

State is maintained in memory for the lifetime of the application
process. Conversation data is not persisted to an external database
and is lost when the application process restarts.
"""

from copy import deepcopy
from typing import Any


# ---------------------------------------------------------
# Default conversation state
# ---------------------------------------------------------

# Each session receives an independent copy of this structure.
# Mutable fields must not be shared between different sessions.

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


# In-memory storage indexed by normalized session identifiers.
# Each session maintains its own conversation state and history.

_SESSION_STORE: dict[str, dict[str, Any]] = {}


# ---------------------------------------------------------
# Session validation
# ---------------------------------------------------------

def _validate_session_id(session_id: str) -> str:
    """
    Validate and normalize a conversation session identifier.

    Args:
        session_id (str):
            Identifier associated with a conversation session.

    Returns:
        str:
            Session identifier with surrounding whitespace removed.

    Raises:
        ValueError:
            If the identifier is not a string or is empty.
    """

    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    return session_id.strip()


def session_exists(session_id: str) -> bool:
    """
    Determine whether a conversation session already exists.

    Args:
        session_id (str):
            Identifier of the conversation session.

    Returns:
        bool:
            True if the session exists in the session store;
            otherwise, False.

    Raises:
        ValueError:
            If the session identifier is invalid.

    Note:
        This function checks session existence without creating
        a new conversation state.
    """

    normalized_id = _validate_session_id(session_id)

    return normalized_id in _SESSION_STORE


# ---------------------------------------------------------
# Conversation state retrieval and updates
# ---------------------------------------------------------

def get_state(session_id: str) -> dict[str, Any]:
    """
    Retrieve the current conversation state for a session.

    A new session is initialized automatically when the supplied
    identifier does not exist in the session store.

    Args:
        session_id (str):
            Identifier of the conversation session.

    Returns:
        dict[str, Any]:
            Independent copy of the current conversation state.

    Raises:
        ValueError:
            If the session identifier is invalid.

    Note:
        Deep copying prevents external components from modifying
        internally stored state without using the state update
        interface.
    """

    normalized_id = _validate_session_id(session_id)

    # Initialize an independent state for a new session.
    if normalized_id not in _SESSION_STORE:
        _SESSION_STORE[normalized_id] = deepcopy(_DEFAULT_STATE)

    # Protect the internal session store from external mutation.
    return deepcopy(_SESSION_STORE[normalized_id])


def update_state(
    session_id: str,
    updates: dict[str, Any],
    allow_none_fields: set[str] | frozenset[str] | None = None,
) -> dict[str, Any]:
    """
    Update selected fields in a session's conversation state.

    Existing fields that are not included in the update remain
    unchanged. By default, None values are ignored to prevent
    previously established conversion parameters from being
    accidentally overwritten.

    Fields may be explicitly cleared by including their names
    in allow_none_fields.

    Args:
        session_id (str):
            Identifier of the conversation session.

        updates (dict[str, Any]):
            Mapping of supported state fields to their new values.

        allow_none_fields (set[str] or frozenset[str], optional):
            Field names that may explicitly be assigned None.

    Returns:
        dict[str, Any]:
            Independent copy of the updated conversation state.

    Raises:
        ValueError:
            If the session identifier is invalid.

        TypeError:
            If updates is not a dictionary.

        KeyError:
            If an unsupported conversation state field is supplied.

    Example:
        update_state(
            session_id,
            {
                "amount": 100,
                "from_currency": "USD",
                "to_currency": "INR"
            }
        )

    Note:
        Selective updates support multi-turn conversations by
        retaining previously established conversion parameters
        when only one parameter changes.
    """

    normalized_id = _validate_session_id(session_id)

    if not isinstance(updates, dict):
        raise TypeError("Updates must be provided as a dictionary.")

    current_state = get_state(normalized_id)
    allowed_none = allow_none_fields or set()

    for key, value in updates.items():

        # Restrict updates to fields defined by the state schema.
        if key not in _DEFAULT_STATE:
            raise KeyError(f"Unsupported state field: {key}")

        # Preserve existing values unless clearing is intentional.
        if value is None and key not in allowed_none:
            continue

        # Copy mutable values before storing them internally.
        current_state[key] = deepcopy(value)

    # Store the updated session state and return an independent copy.
    _SESSION_STORE[normalized_id] = current_state

    return deepcopy(current_state)


# ---------------------------------------------------------
# Clarification state management
# ---------------------------------------------------------

def clear_pending_field(session_id: str) -> dict[str, Any]:
    """
    Clear the pending clarification field for a session.

    This function is used when missing or ambiguous conversion
    information has been resolved.

    Args:
        session_id (str):
            Identifier of the conversation session.

    Returns:
        dict[str, Any]:
            Updated conversation state with no pending field.

    Raises:
        ValueError:
            If the session identifier is invalid.
    """

    # Explicitly allow None to clear the clarification field.
    return update_state(
        session_id,
        {"pending_field": None},
        allow_none_fields={"pending_field"},
    )


# ---------------------------------------------------------
# Conversation reset
# ---------------------------------------------------------

def reset_state(session_id: str) -> dict[str, Any]:
    """
    Reset a session to its default conversation state.

    Clears all stored conversion parameters, pending clarification
    requirements, conversion results, and conversation histories.

    Args:
        session_id (str):
            Identifier of the conversation session.

    Returns:
        dict[str, Any]:
            Independent copy of the newly initialized state.

    Raises:
        ValueError:
            If the session identifier is invalid.

    Note:
        Resetting one session does not affect other sessions.
        The session identifier remains registered in the store.
    """

    normalized_id = _validate_session_id(session_id)

    # Replace existing state with an independent default state.
    _SESSION_STORE[normalized_id] = deepcopy(_DEFAULT_STATE)

    return get_state(normalized_id)


# ---------------------------------------------------------
# Conversion result management
# ---------------------------------------------------------

def save_conversion(
    session_id: str,
    result: dict[str, Any],
) -> dict[str, Any]:
    """
    Store a completed conversion result for a session.

    The result becomes the most recent conversion and is also
    appended to the session's conversion history.

    Args:
        session_id (str):
            Identifier of the conversation session.

        result (dict[str, Any]):
            Structured result produced by a successful
            currency conversion.

    Returns:
        dict[str, Any]:
            Independent copy of the updated conversation state.

    Raises:
        ValueError:
            If the session identifier is invalid.

        TypeError:
            If the conversion result is not a dictionary.

    Note:
        Conversion result validation is performed by the calling
        application components before the result is stored.
    """

    normalized_id = _validate_session_id(session_id)

    if not isinstance(result, dict):
        raise TypeError("Conversion result must be a dictionary.")

    state = get_state(normalized_id)

    # Protect stored conversion data from external modification.
    stored_result = deepcopy(result)

    # Maintain the latest successful conversion separately
    # from the complete conversion history.
    state["last_result"] = stored_result

    state["conversion_history"].append(
        deepcopy(stored_result)
    )

    _SESSION_STORE[normalized_id] = state

    return deepcopy(state)


def get_last_conversion(
    session_id: str,
) -> dict[str, Any] | None:
    """
    Retrieve the most recent successful conversion result.

    Args:
        session_id (str):
            Identifier of the conversation session.

    Returns:
        dict[str, Any] or None:
            Independent copy of the latest conversion result,
            or None if no successful conversion has been stored.

    Raises:
        ValueError:
            If the session identifier is invalid.
    """

    state = get_state(session_id)

    return deepcopy(state["last_result"])


def get_conversion_history(
    session_id: str,
) -> list[dict[str, Any]]:
    """
    Retrieve all saved conversion results for a session.

    Args:
        session_id (str):
            Identifier of the conversation session.

    Returns:
        list[dict[str, Any]]:
            Independent copy of successful conversion results
            in the order in which they were stored.

            Returns an empty list if no conversions have
            been completed.

    Raises:
        ValueError:
            If the session identifier is invalid.
    """

    state = get_state(session_id)

    return deepcopy(state["conversion_history"])


# ---------------------------------------------------------
# Conversation message history
# ---------------------------------------------------------

def add_message(
    session_id: str,
    role: str,
    message: str,
) -> dict[str, Any]:
    """
    Append a message to a session's conversation history.

    Messages are stored in chronological insertion order and
    associated with either the user or the assistant.

    Args:
        session_id (str):
            Identifier of the conversation session.

        role (str):
            Message author, either "user" or "assistant".

        message (str):
            Non-empty textual message to store.

    Returns:
        dict[str, Any]:
            Independent copy of the updated conversation state.

    Raises:
        ValueError:
            If the session identifier is invalid, the role is
            unsupported, or the message is empty or not a string.

    Example:
        add_message(
            session_id,
            "user",
            "Convert 100 USD to INR"
        )
    """

    normalized_id = _validate_session_id(session_id)

    # Restrict conversation history to supported message roles.
    if role not in {"user", "assistant"}:
        raise ValueError("Role must be 'user' or 'assistant'.")

    # Reject empty or invalid message content.
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty.")

    state = get_state(normalized_id)

    # Store the message using a consistent structured format.
    state["conversation_history"].append({
        "role": role,
        "message": message.strip(),
    })

    _SESSION_STORE[normalized_id] = state

    return deepcopy(state)


def get_conversation_history(
    session_id: str,
) -> list[dict[str, str]]:
    """
    Retrieve the ordered conversation history for a session.

    Args:
        session_id (str):
            Identifier of the conversation session.

    Returns:
        list[dict[str, str]]:
            Independent copy of conversation messages.

            Each message contains:
                - role: User or assistant message author.
                - message: Stored textual message.

            Returns an empty list when no messages have
            been recorded.

    Raises:
        ValueError:
            If the session identifier is invalid.

    Note:
        Returning a deep copy prevents callers from modifying
        the internally stored conversation history.
    """

    state = get_state(session_id)

    return deepcopy(state["conversation_history"])
