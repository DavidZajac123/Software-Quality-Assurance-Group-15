"""Statement coverage tests for CreateTransaction."""

from transactions.create_transaction import CreateTransaction
from state.user_type import UserType
from state.user_account import UserAccount


class TestInit:
    """Tests CreateTransaction.__init__."""

    def test_init_stores_fields(self):
        transaction = CreateTransaction("01", "NewUser", UserType.FULL_STANDARD)
        assert transaction.record == "01"
        assert transaction._username == "NewUser"
        assert transaction._user_type == UserType.FULL_STANDARD


class TestCode:
    """Tests CreateTransaction.code."""

    def test_code_returns_01(self):
        transaction = CreateTransaction("01", "NewUser", UserType.FULL_STANDARD)
        assert transaction.code() == "01"


class TestValidate:
    """Tests CreateTransaction.validate."""

    def test_validate_new_user(self, make_state):
        state = make_state()
        transaction = CreateTransaction("01", "NewUser", UserType.FULL_STANDARD)
        assert transaction.validate(state) == ""

    def test_validate_duplicate_user(self, make_state):
        state = make_state()
        transaction = CreateTransaction("01", "FullUser", UserType.FULL_STANDARD)
        assert transaction.validate(state) != ""

    def test_validate_account_manager(self, make_state):
        state = make_state()
        transaction = CreateTransaction("01", "Manager1", UserType.ACCOUNT_MANAGER)
        assert transaction.validate(state) == ""


class TestApply:
    """Tests CreateTransaction.apply."""

    def test_apply_adds_account(self, make_state):
        state = make_state()
        transaction = CreateTransaction("01", "NewUser", UserType.FULL_STANDARD)
        transaction.apply(state)
        assert state.accounts()[-1] == UserAccount("NewUser", UserType.FULL_STANDARD, 0)
        assert len(state.accounts()) == 5
