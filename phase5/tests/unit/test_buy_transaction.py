"""Statement coverage tests for BuyTransaction."""

from transactions.buy_transaction import BuyTransaction
from state.game_listing import GameListing
from state.owned_game import OwnedGame


class TestInit:
    """Tests BuyTransaction.__init__."""

    def test_init_stores_fields(self):
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "FullUser", 5000)
        assert transaction.record == "04"
        assert transaction._game_name == "Minecraft"
        assert transaction._seller == "Seller1"
        assert transaction._buyer == "FullUser"
        assert transaction._price_cents == 5000


class TestCode:
    """Tests BuyTransaction.code."""

    def test_code_returns_04(self):
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "FullUser", 5000)
        assert transaction.code() == "04"


class TestValidate:
    """Tests BuyTransaction.validate."""

    def test_validate_valid_purchase(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "FullUser", 5000)
        assert transaction.validate(state) == ""

    def test_validate_missing_buyer(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "UnknownUser", 5000)
        assert transaction.validate(state) != ""

    def test_validate_missing_seller(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Minecraft", "UnknownUser", "FullUser", 5000)
        assert transaction.validate(state) != ""

    def test_validate_already_owned(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Terraria", "FullUser", "Buyer1", 1000)
        assert transaction.validate(state) != ""

    def test_validate_insufficient_credit(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "Buyer1", 5000)
        assert transaction.validate(state) != ""

    def test_validate_exact_credit(self, make_state):
        state = make_state()
        state.change_credit("Buyer1", 3000)
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "Buyer1", 5000)
        assert transaction.validate(state) == ""

    def test_validate_unlisted_game(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Portal", "Seller1", "FullUser", 5000)
        assert transaction.validate(state) != ""

    def test_validate_wrong_seller(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Minecraft", "AdminUser", "FullUser", 5000)
        assert transaction.validate(state) != ""

    def test_validate_wrong_price(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "FullUser", 4000)
        assert transaction.validate(state) != ""

    def test_validate_seller_overflow(self, make_state):
        state = make_state()
        state.find_account("Seller1").credit_cents = 99999999
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "FullUser", 5000)
        assert transaction.validate(state) != ""

    def test_validate_seller_exact_maximum(self, make_state):
        state = make_state()
        state.find_account("Seller1").credit_cents = 99994999
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "FullUser", 5000)
        assert transaction.validate(state) == ""


class TestApply:
    """Tests BuyTransaction.apply."""

    def test_apply_transfers_credit_and_game(self, make_state):
        state = make_state()
        transaction = BuyTransaction("04", "Minecraft", "Seller1", "FullUser", 5000)
        transaction.apply(state)
        assert state.find_account("FullUser").credit_cents == 5000
        assert state.find_account("Seller1").credit_cents == 10000
        assert state.collection() == [OwnedGame("Terraria", "Buyer1"), OwnedGame("Minecraft", "FullUser")]
        assert state.find_listing("Minecraft") == GameListing("Minecraft", "Seller1", 5000)
