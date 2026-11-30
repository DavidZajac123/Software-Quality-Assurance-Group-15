"""Statement coverage tests for DeleteTransaction."""

from transactions.delete_transaction import DeleteTransaction
from state.game_listing import GameListing
from state.owned_game import OwnedGame


class TestInit:
    """Tests DeleteTransaction.__init__."""

    def test_init_stores_fields(self):
        transaction = DeleteTransaction("02", "Seller1")
        assert transaction.record == "02"
        assert transaction._username == "Seller1"


class TestCode:
    """Tests DeleteTransaction.code."""

    def test_code_returns_02(self):
        transaction = DeleteTransaction("02", "Seller1")
        assert transaction.code() == "02"


class TestValidate:
    """Tests DeleteTransaction.validate."""

    def test_validate_existing_user(self, make_state):
        state = make_state()
        transaction = DeleteTransaction("02", "Seller1")
        assert transaction.validate(state) == ""

    def test_validate_missing_user(self, make_state):
        state = make_state()
        transaction = DeleteTransaction("02", "UnknownUser")
        assert transaction.validate(state) != ""


class TestApply:
    """Tests DeleteTransaction.apply."""

    def test_apply_removes_account_and_records(self, make_state):
        state = make_state()
        state.add_owned_game(OwnedGame("Minecraft", "Seller1"))
        transaction = DeleteTransaction("02", "Seller1")
        transaction.apply(state)
        assert state.find_account("Seller1") is None
        assert state.listings() == [GameListing("Terraria", "FullUser", 1000)]
        assert state.collection() == [OwnedGame("Terraria", "Buyer1")]
        assert len(state.accounts()) == 3
