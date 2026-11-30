"""Statement coverage tests for SellTransaction."""

from transactions.sell_transaction import SellTransaction
from state.game_listing import GameListing


class TestInit:
    """Tests SellTransaction.__init__."""

    def test_init_stores_fields(self):
        transaction = SellTransaction("03", "Portal", "Seller1", 2000)
        assert transaction.record == "03"
        assert transaction._game_name == "Portal"
        assert transaction._seller == "Seller1"
        assert transaction._price_cents == 2000


class TestCode:
    """Tests SellTransaction.code."""

    def test_code_returns_03(self):
        transaction = SellTransaction("03", "Portal", "Seller1", 2000)
        assert transaction.code() == "03"


class TestValidate:
    """Tests SellTransaction.validate."""

    def test_validate_new_listing(self, make_state):
        state = make_state()
        transaction = SellTransaction("03", "Portal", "Seller1", 2000)
        assert transaction.validate(state) == ""

    def test_validate_missing_seller(self, make_state):
        state = make_state()
        transaction = SellTransaction("03", "Portal", "UnknownUser", 2000)
        assert transaction.validate(state) != ""

    def test_validate_duplicate_listing(self, make_state):
        state = make_state()
        transaction = SellTransaction("03", "Minecraft", "FullUser", 5000)
        assert transaction.validate(state) != ""


class TestApply:
    """Tests SellTransaction.apply."""

    def test_apply_adds_listing(self, make_state):
        state = make_state()
        transaction = SellTransaction("03", "Portal", "Seller1", 2000)
        transaction.apply(state)
        assert state.listings()[-1] == GameListing("Portal", "Seller1", 2000)
        assert len(state.listings()) == 3
