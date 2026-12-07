
"""
Currency Conversion Assistant

This module provides the conversational user interface
and connects user interactions to the application controller.
"""

import logging
from uuid import uuid4

import streamlit as st

from src.application_controller import (
    initialize_application,
    process_user_message,
    reset_application_session
)


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Currency Conversion Assistant",
    page_icon="💱",
    layout="wide",
    initial_sidebar_state="expanded"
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
    "Convert 100 dollars to rupees"
]


# ---------------------------------------------------------
# Session initialization
# ---------------------------------------------------------

def initialize_session():
    """Initialize session-specific application data."""

    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid4())

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": WELCOME_MESSAGE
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

def reset_conversation():
    """Reset backend state and start a fresh conversation."""

    result = reset_application_session(
        st.session_state.session_id,
        st.session_state.application
    )

    if result.get("status") != "success":
        logger.warning(
            "Backend reset unsuccessful. Starting a new session."
        )

    # A new session ID prevents reuse of previous context.
    st.session_state.session_id = str(uuid4())

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": WELCOME_MESSAGE
        }
    ]

    st.session_state.last_conversion = None
    st.session_state.pending_query = None


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------

def render_sidebar():
    """Display application controls and example queries."""

    with st.sidebar:

        st.title("💱 Currency Assistant")

        st.caption(
            "Conversational AI | Group 25 | Phase I"
        )

        st.divider()

        if st.button(
            "🔄 New Conversation",
            use_container_width=True
        ):
            reset_conversation()
            st.rerun()

        st.subheader("Example Queries")

        for index, query in enumerate(EXAMPLE_QUERIES):

            if st.button(
                query,
                key=f"example_{index}",
                use_container_width=True
            ):
                st.session_state.pending_query = query

        st.divider()

        st.subheader("About")

        st.write(
            "This assistant supports conversational "
            "currency conversion, clarification questions "
            "and follow-up requests."
        )

        st.info(
            "Exchange rates are based on dated sample "
            "data for academic demonstration purposes. "
            "They are not live financial market rates."
        )

        with st.expander("Session Information"):

            st.caption("Current Session ID")

            st.code(
                st.session_state.session_id,
                language=None
            )

            st.write(
                "Messages:",
                len(st.session_state.messages)
            )

        st.divider()

        st.caption(
            "BITS Pilani WILP | Conversational AI"
        )


# ---------------------------------------------------------
# Conversion result display
# ---------------------------------------------------------

def render_conversion_result(data):
    """Display structured conversion information."""

    if not isinstance(data, dict):
        return

    amount = data.get("amount")
    source = data.get("from_currency")
    target = data.get("to_currency")
    converted = data.get("converted_amount")
    rate = data.get("exchange_rate")
    rate_date = data.get("rate_date")

    if converted is None:
        return

    try:
        formatted_amount = f"{float(amount):,.2f}"
        formatted_converted = f"{float(converted):,.2f}"

    except (TypeError, ValueError):
        formatted_amount = str(amount)
        formatted_converted = str(converted)

    with st.container(border=True):

        st.subheader("Conversion Result")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                label="Original Amount",
                value=f"{formatted_amount} {source}"
            )

        with col2:
            st.metric(
                label="Converted Amount",
                value=f"{formatted_converted} {target}"
            )

        if rate is not None:
            st.write(
                f"**Exchange Rate:** "
                f"1 {source} = {rate} {target}"
            )

        if rate_date:
            st.caption(f"Rate Date: {rate_date}")

        st.caption("Based on sample exchange rate data.")


# ---------------------------------------------------------
# Chat message rendering
# ---------------------------------------------------------

def render_message(message):
    """Render a user or assistant message."""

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

        if status == "success" and data:
            render_conversion_result(data)


def render_chat_history():
    """Display all messages in the current conversation."""

    for message in st.session_state.messages:
        render_message(message)


# ---------------------------------------------------------
# User message processing
# ---------------------------------------------------------

def handle_user_message(message):
    """Send user input to the application controller."""

    if not isinstance(message, str):
        return

    message = message.strip()

    if not message:
        return

    # Store and display user message.
    user_message = {
        "role": "user",
        "content": message
    }

    st.session_state.messages.append(user_message)

    render_message(user_message)

    # Process message through the integration layer.
    with st.spinner("Processing your request..."):

        try:
            result = process_user_message(
                message=message,
                session_id=st.session_state.session_id,
                application=st.session_state.application
            )

            if not isinstance(result, dict):
                raise TypeError(
                    "Invalid application response."
                )

        except Exception:

            logger.exception(
                "Unable to process user message."
            )

            result = {
                "status": "error",
                "message": (
                    "Unable to process your request. "
                    "Please try again."
                ),
                "data": None,
                "error": "UI_PROCESSING_ERROR"
            }

    # Prepare assistant message.
    assistant_message = {
        "role": "assistant",
        "content": result.get(
            "message",
            "No response received."
        ),
        "status": result.get("status", "error"),
        "data": result.get("data")
    }

    # Preserve conversation history.
    st.session_state.messages.append(
        assistant_message
    )

    # Store latest successful conversion.
    if result.get("status") == "success":
        st.session_state.last_conversion = result.get("data")

    # Display assistant response.
    render_message(assistant_message)


# ---------------------------------------------------------
# Main application
# ---------------------------------------------------------

def main():
    """Run the Streamlit conversational application."""

    initialize_session()

    render_sidebar()

    st.title("💱 Currency Conversion Assistant")

    st.caption(
        "Convert currencies naturally through conversation."
    )

    st.divider()

    # Restore conversation history after Streamlit reruns.
    render_chat_history()

    # Accept free-text user input.
    user_input = st.chat_input(
        "Enter your currency conversion request..."
    )

    # Process selected example query.
    if st.session_state.pending_query:

        selected_query = st.session_state.pending_query

        st.session_state.pending_query = None

        handle_user_message(selected_query)

    elif user_input:

        handle_user_message(user_input)


if __name__ == "__main__":
    main()
