"""Statement coverage unit tests for EndOfSessionTransaction."""

from copy import deepcopy

from state.system_state import SystemState
from transactions.end_of_session_transaction import EndOfSessionTransaction


class TestCode:
    """Tests the end-of-session transaction code."""

    def test_code_returns_00(self):
        transaction = EndOfSessionTransaction("00")

        assert transaction.code() == "00"


class TestValidate:
    """Tests validation of end-of-session transactions."""

    def test_validate_populated_state(self, make_state):
        state = make_state()
        transaction = EndOfSessionTransaction("00")

        assert transaction.validate(state) == ""

    def test_validate_empty_state(self):
        state = SystemState([], [], [])
        transaction = EndOfSessionTransaction("00")

        assert transaction.validate(state) == ""


class TestApply:
    """Tests applying end-of-session transactions."""

    def test_apply_preserves_populated_state(self, make_state):
        state = make_state()
        transaction = EndOfSessionTransaction("00")

        # Save independent copies of the original records.
        accounts = deepcopy(state.accounts())
        listings = deepcopy(state.listings())
        collection = deepcopy(state.collection())

        transaction.apply(state)

        assert state.accounts() == accounts
        assert state.listings() == listings
        assert state.collection() == collection

    def test_apply_preserves_empty_state(self):
        state = SystemState([], [], [])
        transaction = EndOfSessionTransaction("00")

        transaction.apply(state)

        assert state.accounts() == []
        assert state.listings() == []
        assert state.collection() == []