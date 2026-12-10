
"""
Currency Conversion Assistant
=============================

Provides the Streamlit conversational user interface for the
currency conversion assistant and connects user interactions
to the application controller.

Responsibilities:
    - Configure and render the conversational interface.
    - Initialize independent application sessions.
    - Accept natural-language conversion requests.
    - Provide selectable example queries.
    - Maintain and display conversation history.
    - Display structured currency conversion results.
    - Present clarification questions and error messages.
    - Synchronize frontend and backend conversation resets.
    - Preserve the latest successful conversion result.

Design principles:
    - Separation of presentation and business logic.
    - Session-specific conversation management.
    - Structured communication with the application controller.
    - Consistent and accessible response presentation.
    - Graceful handling of unexpected application errors.

Currency extraction, validation, clarification, conversation
state management, and exchange rate calculations are delegated
to the backend application components.

The application uses dated sample exchange rates rather than
live financial market data.

Run the application using:

    uv run streamlit run app.py
"""

import logging
import re
from uuid import uuid4

import streamlit as st

from src.application_controller import (
    initialize_application,
    process_user_message,
    reset_application_session,
)

from src.response_generator import validate_response_contract


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Currency Conversion Assistant",
    page_icon="💱",
    layout="wide",
    initial_sidebar_state="expanded",
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# Application constants
# ---------------------------------------------------------

WELCOME_MESSAGE = (
    "Hello! I am your Currency Conversion Assistant. "
    "I can help you convert amounts between currencies "
    "using dated sample exchange rates.\n\n"
    "What would you like to convert today?"
)


EXAMPLE_QUERIES = [
    "Convert 100 USD to INR",
    "Convert 50 EUR to GBP",
    "Convert 200 USD",
    "Change the amount to 500",
    "Convert 100 dollars to rupees",
]


# Text commands supported by the conversation reset interface.

RESET_COMMANDS = {
    "reset",
    "reset conversation",
    "clear conversation",
    "new conversation",
    "start over",
    "restart",
}


# Required fields for a completed currency conversion result.

CONVERSION_RESULT_FIELDS = {
    "amount",
    "from_currency",
    "to_currency",
    "converted_amount",
    "exchange_rate",
    "rate_date",
}


# ---------------------------------------------------------
# Session initialization
# ---------------------------------------------------------

def initialize_session():
    """
    Initialize session-specific application data.

    Streamlit reruns the application script after user
    interactions. Session state preserves application data
    across these reruns.

    Session attributes:
        session_id:
            Unique identifier used by the backend state manager.

        messages:
            Ordered collection of user and assistant messages.

        application:
            Initialized backend application components.

        last_conversion:
            Most recent successful currency conversion result.

        pending_query:
            Example query selected through the sidebar.

    Note:
        Existing session values are preserved during reruns.
        A new identifier is generated only when initializing
        a session or starting a new conversation.
    """

    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid4())

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": WELCOME_MESSAGE,
            }
        ]

    if "application" not in st.session_state:
        st.session_state.application = initialize_application()

    if "last_conversion" not in st.session_state:
        st.session_state.last_conversion = None

    if "pending_query" not in st.session_state:
        st.session_state.pending_query = None


# ---------------------------------------------------------
# Conversation reset
# ---------------------------------------------------------

def clear_frontend_conversation(
    message=WELCOME_MESSAGE,
    create_new_session=False,
):
    """
    Clear conversation information stored by the interface.

    Args:
        message (str):
            Initial assistant message displayed after resetting
            the conversation.

        create_new_session (bool):
            Whether to generate a new backend session identifier.

    Note:
        This function resets frontend state only. Backend state
        must be reset separately before calling this function.
    """

    if create_new_session:
        st.session_state.session_id = str(uuid4())

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": message,
        }
    ]

    st.session_state.last_conversion = None
    st.session_state.pending_query = None


def reset_conversation():
    """
    Reset backend state and start a fresh conversation.

    The existing backend session is reset before a new session
    identifier is generated. This prevents previous conversion
    parameters and conversation context from being reused.

    If the backend reset fails, a new session identifier still
    isolates the new conversation from the previous session.
    """

    try:
        result = reset_application_session(
            st.session_state.session_id,
            st.session_state.application,
        )

        if result.get("status") != "success":
            logger.warning(
                "Backend reset unsuccessful. "
                "Starting a new session."
            )

    except Exception:
        logger.exception(
            "Unable to reset the previous backend session."
        )

    # Start a new frontend conversation with an independent
    # backend session identifier.
    clear_frontend_conversation(
        create_new_session=True,
    )


def is_reset_command(message):
    """
    Determine whether a message is a conversation reset command.

    Args:
        message (str):
            User-provided conversational input.

    Returns:
        bool:
            True when the normalized message matches a supported
            reset command; otherwise, False.

    Note:
        Reset detection is used to synchronize the interface
        after a successful backend reset. The application
        controller remains responsible for resetting backend state.
    """

    if not isinstance(message, str):
        return False

    normalized_message = message.strip().lower()

    # Remove surrounding punctuation and normalize whitespace.
    normalized_message = re.sub(
        r"^[^\w]+|[^\w]+$",
        "",
        normalized_message,
    )

    normalized_message = " ".join(
        normalized_message.split()
    )

    return normalized_message in RESET_COMMANDS


# ---------------------------------------------------------
# Conversion result validation
# ---------------------------------------------------------

def is_conversion_result(data):
    """
    Determine whether a response contains a completed
    currency conversion result.

    Args:
        data (dict or None):
            Structured response payload returned by the
            application controller.

    Returns:
        bool:
            True when all required conversion result fields
            are present and contain values.

    Note:
        Successful greetings and conversation reset responses
        do not contain completed conversion results.
    """

    if not isinstance(data, dict):
        return False

    if not CONVERSION_RESULT_FIELDS.issubset(data):
        return False

    return all(
        data[field] is not None
        for field in CONVERSION_RESULT_FIELDS
    )


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------

def render_sidebar():
    """
    Render application controls and supporting information.

    The sidebar provides conversation reset controls, example
    conversion requests, application information, the latest
    successful conversion, and session diagnostics.
    """

    with st.sidebar:

        st.title("💱 Currency Assistant")

        st.caption(
            "Conversational Currency Conversion"
        )

        st.divider()

        # Start a fresh conversation when requested.
        if st.button(
            "🔄 New Conversation",
            width="stretch",
        ):
            reset_conversation()
            st.rerun()

        st.subheader("Example Queries")

        # Example queries are processed through the same
        # backend pipeline as manually entered messages.
        for index, query in enumerate(EXAMPLE_QUERIES):

            if st.button(
                query,
                key=f"example_{index}",
                width="stretch",
            ):
                st.session_state.pending_query = query

        st.divider()

        # Display the latest completed conversion without
        # replacing it during greetings or clarification turns.
        last_conversion = st.session_state.last_conversion

        if is_conversion_result(last_conversion):

            st.subheader("Latest Conversion")

            source = last_conversion["from_currency"]
            target = last_conversion["to_currency"]

            amount = last_conversion["amount"]
            converted = last_conversion["converted_amount"]

            st.caption(
                f"{amount:,.2f} {source}"
            )

            st.metric(
                label="Converted Amount",
                value=f"{converted:,.2f} {target}",
            )

            st.caption(
                f"Rate Date: {last_conversion['rate_date']}"
            )

            st.divider()

        st.subheader("About")

        st.write(
            "This assistant supports conversational "
            "currency conversion, clarification questions, "
            "corrections, and follow-up requests."
        )

        # Clearly communicate the limitations of the sample
        # exchange rate dataset.
        st.info(
            "Exchange rates are based on dated sample data. "
            "They are not live financial market rates and "
            "should not be used for financial transactions."
        )

        with st.expander("Supported Features"):

            st.markdown(
                "- Natural-language conversion requests\n"
                "- Currency name clarification\n"
                "- Missing information handling\n"
                "- Multi-turn conversation context\n"
                "- Amount and currency corrections\n"
                "- Historical sample exchange rates\n"
                "- Conversation reset"
            )

        # Session diagnostics support testing and
        # troubleshooting without exposing backend internals.
        with st.expander("Session Information"):

            st.caption("Current Session ID")

            st.code(
                st.session_state.session_id,
                language=None,
            )

            st.write(
                "Messages:",
                len(st.session_state.messages),
            )

        st.divider()

        st.caption(
            "Powered by a rule-based conversational pipeline."
        )


# ---------------------------------------------------------
# Conversion result display
# ---------------------------------------------------------

def render_conversion_result(data):
    """
    Display structured information for a completed conversion.

    Args:
        data (dict):
            Successful conversion result containing the original
            amount, source currency, target currency, converted
            amount, applied exchange rate, and rate date.

    Note:
        Numerical formatting is performed for presentation only.
        Currency conversion calculations and monetary rounding
        are handled by the backend currency conversion engine.
    """

    # Avoid displaying incomplete or non-conversion payloads.
    if not is_conversion_result(data):
        return

    amount = data["amount"]
    source = data["from_currency"]
    target = data["to_currency"]
    converted = data["converted_amount"]
    rate = data["exchange_rate"]
    rate_date = data["rate_date"]

    # Format monetary values consistently for display.
    try:
        formatted_amount = f"{float(amount):,.2f}"
        formatted_converted = f"{float(converted):,.2f}"

    except (TypeError, ValueError, OverflowError):
        formatted_amount = str(amount)
        formatted_converted = str(converted)

    with st.container(border=True):

        st.subheader("Conversion Result")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                label="Original Amount",
                value=f"{formatted_amount} {source}",
            )

        with col2:
            st.metric(
                label="Converted Amount",
                value=f"{formatted_converted} {target}",
            )

        # Include the applied rate and date to make the
        # conversion result transparent and reproducible.
        st.write(
            f"**Exchange Rate:** "
            f"1 {source} = {rate} {target}"
        )

        st.caption(
            f"Rate Date: {rate_date}"
        )

        st.caption(
            "Based on dated sample exchange rate data."
        )


# ---------------------------------------------------------
# Chat message rendering
# ---------------------------------------------------------

def render_message(message):
    """
    Render a user or assistant message in the chat interface.

    Args:
        message (dict):
            Chat message containing the author role, textual
            content, and optional response status and data.

    Response presentation:
        success:
            Display the response message and conversion card
            when a completed conversion result is available.

        clarification:
            Display the clarification question and indicate
            that additional information is required.

        error:
            Display the user-facing error message.

    User messages and ordinary assistant messages are
    displayed as standard chat content.
    """

    role = message.get("role", "assistant")
    content = message.get("content", "")
    status = message.get("status")
    data = message.get("data")

    with st.chat_message(role):

        if status == "error":

            st.error(content)

        elif status == "clarification":

            st.markdown(content)

            st.caption(
                "Additional information required"
            )

        else:

            st.markdown(content)

        # Only completed currency conversions receive a
        # structured conversion result card.
        if status == "success" and is_conversion_result(data):

            render_conversion_result(data)


def render_chat_history():
    """
    Restore the ordered conversation history.

    Streamlit reruns the application script after interactions.
    Previously stored messages are rendered again to maintain
    a continuous conversational experience.
    """

    for message in st.session_state.messages:
        render_message(message)


# ---------------------------------------------------------
# User message processing
# ---------------------------------------------------------

def handle_user_message(message):
    """
    Process a user message through the application controller.

    Processing workflow:
        1. Validate the incoming message.
        2. Store the user message in frontend history.
        3. Submit the message to the application controller.
        4. Validate the standardized backend response.
        5. Synchronize conversation reset when applicable.
        6. Store the assistant response.
        7. Preserve completed conversion results.
        8. Refresh the interface.

    Args:
        message (str):
            Natural-language conversion request, clarification
            response, follow-up request, or conversation command.

    Note:
        Conversation interpretation, validation, clarification,
        and conversion calculations are delegated to the
        application controller.

        Unexpected backend errors are logged and converted
        into user-friendly application responses.
    """

    # Reject invalid or empty user messages.
    if not isinstance(message, str):
        return

    message = message.strip()

    if not message:
        return

    # Store and display the incoming user message.
    user_message = {
        "role": "user",
        "content": message,
    }

    st.session_state.messages.append(user_message)

    render_message(user_message)

    # Submit the request through the application integration
    # layer using the current conversation session.
    with st.spinner("Processing your request..."):

        try:

            result = process_user_message(
                message=message,
                session_id=st.session_state.session_id,
                application=st.session_state.application,
            )

            # Verify the response structure before using it
            # in the presentation layer.
            if not validate_response_contract(result):
                raise ValueError(
                    "Invalid application response contract."
                )

        except Exception:

            logger.exception(
                "Unable to process user message."
            )

            # Return a consistent user-facing error without
            # exposing internal exception details.
            result = {
                "status": "error",
                "message": (
                    "Unable to process your request. "
                    "Please try again."
                ),
                "data": None,
                "error": "UI_PROCESSING_ERROR",
            }

    # Synchronize frontend state after a successful
    # text-based conversation reset.
    #
    # The controller has already reset the backend state,
    # so a second backend reset is unnecessary.
    if (
        is_reset_command(message)
        and result["status"] == "success"
        and result["data"] is None
    ):

        clear_frontend_conversation(
            message=result["message"],
            create_new_session=False,
        )

        st.rerun()

    # Prepare the assistant message for persistent
    # frontend conversation history.
    assistant_message = {
        "role": "assistant",
        "content": result["message"],
        "status": result["status"],
        "data": result["data"],
    }

    st.session_state.messages.append(
        assistant_message
    )

    # Update the latest conversion only when the response
    # contains a completed successful currency conversion.
    #
    # Greetings, clarification questions, and error responses
    # must not overwrite the previous successful result.
    if (
        result["status"] == "success"
        and is_conversion_result(result["data"])
    ):

        st.session_state.last_conversion = result["data"]

    # Refresh the interface so conversation history,
    # message counts, and the latest conversion sidebar
    # remain synchronized.
    st.rerun()


# ---------------------------------------------------------
# Main application
# ---------------------------------------------------------

def main():
    """
    Run the Streamlit conversational application.

    Initializes application state, renders the interface,
    restores conversation history, and processes either
    manually entered requests or selected example queries.

    Both input methods use the same application controller
    and conversation session.
    """

    initialize_session()

    render_sidebar()

    st.title(
        "💱 Currency Conversion Assistant"
    )

    st.caption(
        "Convert currencies naturally through conversation."
    )

    st.divider()

    # Restore previously stored messages after a rerun.
    render_chat_history()

    # Accept natural-language user input.
    user_input = st.chat_input(
        "Enter your currency conversion request..."
    )

    # Process a selected example query exactly once.
    if st.session_state.pending_query:

        selected_query = st.session_state.pending_query

        st.session_state.pending_query = None

        handle_user_message(selected_query)

    elif user_input:

        handle_user_message(user_input)


# ---------------------------------------------------------
# Application entry point
# ---------------------------------------------------------

if __name__ == "__main__":
    main()
