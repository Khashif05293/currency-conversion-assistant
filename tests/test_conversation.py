
"""
Automated Tests for Conversation and State Management
=====================================================

Verifies conversation processing, session state management,
context retention, clarification handling, corrections,
conversation history, and session isolation.

Test coverage:
    - Session initialization and state encapsulation.
    - State updates and conversion history.
    - Natural-language conversion requests.
    - Multi-turn conversation context retention.
    - Amount and currency corrections.
    - Missing information and clarification handling.
    - Independent conversation sessions.
    - Conversation reset and invalid input handling.
    - Integration with a mocked currency conversion engine.

Mock exchange rates are used to isolate conversation and
state management behaviour from the exchange rate repository.

Run these tests using:

    uv run pytest tests/test_conversation.py -v
"""

import unittest
from unittest.mock import Mock

from src.conversation_manager import (
    get_conversation_context,
    handle_correction,
    process_followup,
    process_message,
    record_assistant_response,
    record_conversion,
    start_new_conversation,
)

from src.state_manager import (
    _SESSION_STORE,
    add_message,
    clear_pending_field,
    get_conversation_history,
    get_conversion_history,
    get_last_conversion,
    get_state,
    reset_state,
    save_conversion,
    update_state,
)


# ---------------------------------------------------------
# State management tests
# ---------------------------------------------------------

class TestStateManager(unittest.TestCase):
    """
    Verify session state initialization, encapsulation,
    state updates, conversion history, and input validation.
    """

    def setUp(self) -> None:
        """
        Clear stored sessions to ensure independent
        test execution.
        """

        _SESSION_STORE.clear()

    def test_create_new_conversation_state(self) -> None:
        """
        Verify that a new session contains the expected
        default state and rejects invalid session identifiers.
        """

        state = get_state("session-1")

        self.assertEqual(
            state,
            {
                "amount": None,
                "from_currency": None,
                "to_currency": None,
                "rate_date": None,
                "last_result": None,
                "pending_field": None,
                "conversation_history": [],
                "conversion_history": [],
            },
        )

        # Empty and whitespace-only session identifiers
        # must be rejected.
        with self.assertRaises(ValueError):
            get_state("")

        with self.assertRaises(ValueError):
            get_state("   ")

    def test_returned_state_does_not_mutate_internal_store(
        self,
    ) -> None:
        """
        Verify that modifying a returned state object does
        not modify the internally stored session state.
        """

        state = get_state("session-1")

        # Attempt to modify the returned state and its
        # nested history collections.
        state["amount"] = 999

        state["conversation_history"].append(
            {
                "role": "user",
                "message": "tamper",
            }
        )

        state["conversion_history"].append(
            {
                "converted_amount": 999,
            }
        )

        # A fresh read must return the original stored state.
        fresh_read = get_state("session-1")

        self.assertIsNone(fresh_read["amount"])

        self.assertEqual(
            fresh_read["conversation_history"],
            [],
        )

        self.assertEqual(
            fresh_read["conversion_history"],
            [],
        )

    def test_update_state_preserves_unrelated_fields_and_ignores_none(
        self,
    ) -> None:
        """
        Verify that partial state updates preserve unrelated
        fields and do not overwrite valid values with None.

        Also verify explicit pending-field clearing and
        rejection of unsupported state fields.
        """

        update_state(
            "session-1",
            {
                "amount": 100.0,
                "from_currency": "USD",
                "to_currency": "INR",
                "pending_field": "to_currency",
            },
        )

        # Updating the amount and passing None for currency
        # fields must not erase previously stored currencies.
        updated = update_state(
            "session-1",
            {
                "amount": 250.0,
                "from_currency": None,
                "to_currency": None,
            },
        )

        self.assertEqual(updated["amount"], 250.0)

        self.assertEqual(
            updated["from_currency"],
            "USD",
        )

        self.assertEqual(
            updated["to_currency"],
            "INR",
        )

        self.assertEqual(
            updated["pending_field"],
            "to_currency",
        )

        # Pending clarification fields can be cleared
        # explicitly when clarification is completed.
        cleared = clear_pending_field("session-1")

        self.assertIsNone(cleared["pending_field"])

        # Unknown state fields must not be accepted.
        with self.assertRaises(KeyError):
            update_state(
                "session-1",
                {"unsupported_field": 123},
            )

    def test_retrieve_stored_conversion_and_history(
        self,
    ) -> None:
        """
        Verify conversion result storage, conversion history,
        conversation history, and message validation.
        """

        # Deterministic sample results used to verify state
        # storage independently of the conversion engine.
        conversion_1 = {
            "amount": 100.0,
            "from_currency": "USD",
            "to_currency": "INR",
            "rate": 83.5,
            "converted_amount": 8350.0,
        }

        conversion_2 = {
            "amount": 250.0,
            "from_currency": "USD",
            "to_currency": "INR",
            "rate": 83.5,
            "converted_amount": 20875.0,
        }

        save_conversion("session-1", conversion_1)
        save_conversion("session-1", conversion_2)

        # The most recent conversion must be returned
        # independently of the complete conversion history.
        self.assertEqual(
            get_last_conversion("session-1"),
            conversion_2,
        )

        self.assertEqual(
            get_conversion_history("session-1"),
            [conversion_1, conversion_2],
        )

        # Verify ordered storage of user and assistant messages.
        add_message(
            "session-1",
            "user",
            "Convert 100 USD to INR",
        )

        add_message(
            "session-1",
            "assistant",
            "100 USD = 8350 INR",
        )

        self.assertEqual(
            get_conversation_history("session-1"),
            [
                {
                    "role": "user",
                    "message": "Convert 100 USD to INR",
                },
                {
                    "role": "assistant",
                    "message": "100 USD = 8350 INR",
                },
            ],
        )

        # Unsupported message roles must be rejected.
        with self.assertRaises(ValueError):
            add_message(
                "session-1",
                "system",
                "invalid role",
            )

        # Empty or whitespace-only messages must be rejected.
        with self.assertRaises(ValueError):
            add_message(
                "session-1",
                "user",
                "   ",
            )


# ---------------------------------------------------------
# Conversation management tests
# ---------------------------------------------------------

class TestConversationManagerScenarios(unittest.TestCase):
    """
    Verify conversational scenarios, context retention,
    clarification handling, corrections, session isolation,
    and mocked currency conversion integration.
    """

    def setUp(self) -> None:
        """
        Initialize isolated session state and a deterministic
        mock conversion engine for each test.

        Mock exchange rates ensure that conversation tests
        remain independent of the exchange rate dataset.
        """

        _SESSION_STORE.clear()

        self.mock_engine = Mock()

        self.mock_engine.convert.side_effect = (
            lambda amount, from_curr, to_curr, rate_date=None: {
                "amount": amount,
                "from_currency": from_curr,
                "to_currency": to_curr,
                "rate_date": rate_date,
                "rate": (
                    83.0
                    if (from_curr, to_curr) == ("USD", "INR")
                    else 0.92
                ),
                "converted_amount": round(
                    amount * (
                        83.0
                        if (from_curr, to_curr) == ("USD", "INR")
                        else 0.92
                    ),
                    2,
                ),
            }
        )

    # -----------------------------------------------------
    # Scenario 1: Standard conversion request
    # -----------------------------------------------------

    def test_scenario_1_normal_conversation(self) -> None:
        """
        Verify that a complete conversion request extracts
        all required parameters and prepares the request
        for currency conversion.
        """

        response = process_message(
            "Convert 100 USD to INR.",
            "s1",
        )

        self.assertEqual(response["status"], "success")
        self.assertIsNone(response["error"])

        self.assertTrue(
            response["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            response["state"]["amount"],
            100.0,
        )

        self.assertEqual(
            response["state"]["from_currency"],
            "USD",
        )

        self.assertEqual(
            response["state"]["to_currency"],
            "INR",
        )

        self.assertIsNone(
            response["state"]["pending_field"]
        )

        # Simulate the controller passing extracted conversion
        # parameters to the mocked currency conversion engine.
        result = self.mock_engine.convert(
            response["data"]["amount"],
            response["data"]["from_currency"],
            response["data"]["to_currency"],
        )

        record_conversion("s1", result)

        self.mock_engine.convert.assert_called_once_with(
            100.0,
            "USD",
            "INR",
        )

        self.assertEqual(
            get_last_conversion("s1")["converted_amount"],
            8300.0,
        )

    # -----------------------------------------------------
    # Scenario 2: Follow-up amount and context retention
    # -----------------------------------------------------

    def test_scenario_2_context_retention_followup_amount(
        self,
    ) -> None:
        """
        Verify that a follow-up amount reuses the source
        and target currencies from the previous conversation.
        """

        process_message(
            "Convert 100 USD to INR.",
            "s1",
        )

        result_1 = self.mock_engine.convert(
            100.0,
            "USD",
            "INR",
        )

        record_conversion("s1", result_1)

        record_assistant_response(
            "s1",
            "100 USD is 8300 INR.",
        )

        # Supply only a new amount without repeating currencies.
        followup = process_message(
            "What about 250?",
            "s1",
        )

        self.assertEqual(followup["status"], "success")

        self.assertTrue(
            followup["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            followup["data"]["intent"],
            "followup",
        )

        self.assertEqual(
            followup["state"]["amount"],
            250.0,
        )

        self.assertEqual(
            followup["state"]["from_currency"],
            "USD",
        )

        self.assertEqual(
            followup["state"]["to_currency"],
            "INR",
        )

        result_2 = self.mock_engine.convert(
            followup["data"]["amount"],
            followup["data"]["from_currency"],
            followup["data"]["to_currency"],
        )

        record_conversion("s1", result_2)

        self.assertEqual(
            get_last_conversion("s1")["converted_amount"],
            20750.0,
        )

        # Both conversions must remain available in history.
        self.assertEqual(
            len(get_conversion_history("s1")),
            2,
        )

    # -----------------------------------------------------
    # Scenario 3: Target currency correction
    # -----------------------------------------------------

    def test_scenario_3_change_target_currency(self) -> None:
        """
        Verify that changing the target currency preserves
        the previously supplied amount and source currency.
        """

        process_message(
            "Convert 100 USD to INR.",
            "s1",
        )

        updated = process_message(
            "Change the target currency to EUR.",
            "s1",
        )

        self.assertEqual(updated["status"], "success")

        self.assertTrue(
            updated["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            updated["state"]["amount"],
            100.0,
        )

        self.assertEqual(
            updated["state"]["from_currency"],
            "USD",
        )

        self.assertEqual(
            updated["state"]["to_currency"],
            "EUR",
        )

    # -----------------------------------------------------
    # Scenario 4: Source currency correction
    # -----------------------------------------------------

    def test_scenario_4_change_source_currency(self) -> None:
        """
        Verify that changing the source currency preserves
        the previously supplied amount and target currency.
        """

        process_message(
            "Convert 100 USD to INR.",
            "s1",
        )

        updated = process_message(
            "Change USD to GBP.",
            "s1",
        )

        self.assertEqual(updated["status"], "success")

        self.assertTrue(
            updated["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            updated["state"]["amount"],
            100.0,
        )

        self.assertEqual(
            updated["state"]["from_currency"],
            "GBP",
        )

        self.assertEqual(
            updated["state"]["to_currency"],
            "INR",
        )

    # -----------------------------------------------------
    # Scenario 5: Amount correction
    # -----------------------------------------------------

    def test_scenario_5_change_amount(self) -> None:
        """
        Verify that correcting the amount preserves the
        existing source and target currency context.
        """

        process_message(
            "Convert 100 USD to INR.",
            "s1",
        )

        updated = process_message(
            "Actually, make it 500.",
            "s1",
        )

        self.assertEqual(updated["status"], "success")

        self.assertTrue(
            updated["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            updated["state"]["amount"],
            500.0,
        )

        self.assertEqual(
            updated["state"]["from_currency"],
            "USD",
        )

        self.assertEqual(
            updated["state"]["to_currency"],
            "INR",
        )

    # -----------------------------------------------------
    # Scenario 6: Missing information and clarification
    # -----------------------------------------------------

    def test_scenario_6_missing_information_and_clarification_flow(
        self,
    ) -> None:
        """
        Verify that an incomplete conversion request triggers
        clarification and that the missing currency can be
        supplied in a subsequent conversation turn.
        """

        first = process_message(
            "Convert 100 USD.",
            "s1",
        )

        self.assertEqual(
            first["status"],
            "clarification",
        )

        self.assertFalse(
            first["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            first["state"]["amount"],
            100.0,
        )

        self.assertEqual(
            first["state"]["from_currency"],
            "USD",
        )

        self.assertIsNone(
            first["state"]["to_currency"]
        )

        self.assertEqual(
            first["state"]["pending_field"],
            "to_currency",
        )

        self.assertEqual(
            first["data"]["missing_fields"],
            ["to_currency"],
        )

        # Complete the pending request by providing only
        # the missing target currency.
        second = process_message(
            "INR",
            "s1",
        )

        self.assertEqual(
            second["status"],
            "success",
        )

        self.assertTrue(
            second["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            second["data"]["intent"],
            "clarification_response",
        )

        self.assertEqual(
            second["state"]["amount"],
            100.0,
        )

        self.assertEqual(
            second["state"]["from_currency"],
            "USD",
        )

        self.assertEqual(
            second["state"]["to_currency"],
            "INR",
        )

        # Completed clarification must clear the pending
        # field and the missing-field collection.
        self.assertIsNone(
            second["state"]["pending_field"]
        )

        self.assertEqual(
            second["data"]["missing_fields"],
            [],
        )

    # -----------------------------------------------------
    # Scenario 7: Session isolation
    # -----------------------------------------------------

    def test_scenario_7_session_isolation(self) -> None:
        """
        Verify that independent conversation sessions
        maintain separate conversion parameters and that
        resetting one session does not affect another.
        """

        process_message(
            "Convert 100 USD to INR.",
            "user-a",
        )

        process_message(
            "Convert 50 EUR to GBP.",
            "user-b",
        )

        state_a = get_conversation_context("user-a")
        state_b = get_conversation_context("user-b")

        # Verify the first session's independent context.
        self.assertEqual(
            state_a["amount"],
            100.0,
        )

        self.assertEqual(
            state_a["from_currency"],
            "USD",
        )

        self.assertEqual(
            state_a["to_currency"],
            "INR",
        )

        # Verify the second session's independent context.
        self.assertEqual(
            state_b["amount"],
            50.0,
        )

        self.assertEqual(
            state_b["from_currency"],
            "EUR",
        )

        self.assertEqual(
            state_b["to_currency"],
            "GBP",
        )

        # Resetting the first session must not modify
        # the second session's stored conversion parameters.
        start_new_conversation("user-a")

        self.assertIsNone(
            get_conversation_context("user-a")["amount"]
        )

        self.assertEqual(
            get_conversation_context("user-b")["amount"],
            50.0,
        )

    # -----------------------------------------------------
    # Scenario 8: Conversation reset
    # -----------------------------------------------------

    def test_scenario_8_reset_conversation(self) -> None:
        """
        Verify that resetting a conversation clears stored
        conversion parameters, conversion results, and history.

        A subsequent follow-up request must not reuse context
        from the previous conversation.
        """

        process_message(
            "Convert 100 USD to INR.",
            "s1",
        )

        record_conversion(
            "s1",
            {"converted_amount": 8300.0},
        )

        record_assistant_response(
            "s1",
            "100 USD = 8300 INR",
        )

        reset_resp = process_message(
            "Reset",
            "s1",
        )

        self.assertEqual(
            reset_resp["status"],
            "awaiting_input",
        )

        self.assertTrue(
            reset_resp["data"]["reset"]
        )

        self.assertFalse(
            reset_resp["data"]["ready_for_conversion"]
        )

        self.assertIsNone(
            reset_resp["state"]["amount"]
        )

        self.assertIsNone(
            reset_resp["state"]["from_currency"]
        )

        self.assertIsNone(
            reset_resp["state"]["to_currency"]
        )

        self.assertIsNone(
            reset_resp["state"]["last_result"]
        )

        self.assertEqual(
            reset_resp["state"]["conversation_history"],
            [],
        )

        self.assertEqual(
            reset_resp["state"]["conversion_history"],
            [],
        )

        # A follow-up after reset must not reuse currencies
        # from the previous conversation.
        post_reset = process_message(
            "What about 250?",
            "s1",
        )

        self.assertEqual(
            post_reset["status"],
            "clarification",
        )

        self.assertFalse(
            post_reset["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            post_reset["state"]["amount"],
            250.0,
        )

        self.assertIsNone(
            post_reset["state"]["from_currency"]
        )

        self.assertIsNone(
            post_reset["state"]["to_currency"]
        )

    # -----------------------------------------------------
    # Conversation history preservation
    # -----------------------------------------------------

    def test_conversation_history_preserved_across_turns(
        self,
    ) -> None:
        """
        Verify that user and assistant messages are preserved
        in chronological order across multiple turns.
        """

        process_message(
            "Convert 100 USD to INR.",
            "s1",
        )

        record_assistant_response(
            "s1",
            "100 USD = 8300 INR",
        )

        process_message(
            "What about 250?",
            "s1",
        )

        record_assistant_response(
            "s1",
            "250 USD = 20750 INR",
        )

        history = get_conversation_history("s1")

        self.assertEqual(
            len(history),
            4,
        )

        self.assertEqual(
            history,
            [
                {
                    "role": "user",
                    "message": "Convert 100 USD to INR.",
                },
                {
                    "role": "assistant",
                    "message": "100 USD = 8300 INR",
                },
                {
                    "role": "user",
                    "message": "What about 250?",
                },
                {
                    "role": "assistant",
                    "message": "250 USD = 20750 INR",
                },
            ],
        )

    # -----------------------------------------------------
    # Pre-extracted entities and edge cases
    # -----------------------------------------------------

    def test_pre_extracted_entities_and_edge_cases(
        self,
    ) -> None:
        """
        Verify externally extracted entities, currency code
        normalization, clarification completion, date retention,
        negative amount handling, conversation helper functions,
        empty input validation, and explicit state reset.
        """

        # Simulate an upstream natural-language understanding
        # component supplying partial conversion entities.
        resp1 = process_message(
            "Convert 100 USD",
            "s-nlu",
            entities={
                "amount": 100,
                "from_currency": "usd",
                "to_currency": None,
            },
        )

        self.assertEqual(
            resp1["status"],
            "clarification",
        )

        self.assertEqual(
            resp1["state"]["from_currency"],
            "USD",
        )

        self.assertEqual(
            resp1["state"]["pending_field"],
            "to_currency",
        )

        # Supply the missing currency and an explicit rate date
        # through pre-extracted entities.
        resp2 = process_message(
            "to inr",
            "s-nlu",
            entities={
                "to_currency": "inr",
                "rate_date": "2026-01-15",
            },
        )

        self.assertEqual(
            resp2["status"],
            "success",
        )

        self.assertTrue(
            resp2["data"]["ready_for_conversion"]
        )

        self.assertEqual(
            resp2["state"]["amount"],
            100.0,
        )

        self.assertEqual(
            resp2["state"]["from_currency"],
            "USD",
        )

        self.assertEqual(
            resp2["state"]["to_currency"],
            "INR",
        )

        self.assertEqual(
            resp2["state"]["rate_date"],
            "2026-01-15",
        )

        self.assertIsNone(
            resp2["state"]["pending_field"]
        )

        # An invalid negative amount must return an error
        # without replacing the previously valid amount.
        err_resp = process_message(
            "Actually, make it -50.",
            "s-nlu",
        )

        self.assertEqual(
            err_resp["status"],
            "error",
        )

        self.assertIsNotNone(
            err_resp["error"]
        )

        self.assertEqual(
            err_resp["state"]["amount"],
            100.0,
        )

        # Verify correction and follow-up helper functions
        # independently of the main conversation pipeline.
        merged = handle_correction(
            {"to_currency": "eur"},
            resp2["state"],
        )

        self.assertEqual(
            merged["to_currency"],
            "EUR",
        )

        self.assertEqual(
            merged["from_currency"],
            "USD",
        )

        self.assertEqual(
            process_followup(
                "What about 300?",
                resp2["state"],
            ),
            {"amount": 300.0},
        )

        # Whitespace-only messages must be rejected.
        with self.assertRaises(ValueError):
            process_message(
                "   ",
                "s-nlu",
            )

        # Verify explicit state reset independently of
        # natural-language reset command processing.
        reset_state("s-nlu")

        self.assertIsNone(
            get_state("s-nlu")["amount"]
        )


# ---------------------------------------------------------
# Test execution entry point
# ---------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
