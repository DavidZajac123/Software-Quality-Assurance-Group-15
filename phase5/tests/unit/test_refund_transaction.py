"""Statement coverage tests for RefundTransaction."""

from transactions.refund_transaction import RefundTransaction
from state.owned_game import OwnedGame


class TestInit:
    """Tests RefundTransaction.__init__."""

    def test_init_stores_fields(self):
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 1000)
        assert transaction.record == "05"
        assert transaction._buyer == "Buyer1"
        assert transaction._seller == "Seller1"
        assert transaction._amount_cents == 1000


class TestCode:
    """Tests RefundTransaction.code."""

    def test_code_returns_05(self):
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 1000)
        assert transaction.code() == "05"


class TestValidate:
    """Tests RefundTransaction.validate."""

    def test_validate_valid_refund(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 1000)
        assert transaction.validate(state) == ""

    def test_validate_missing_buyer(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "UnknownUser", "Seller1", 1000)
        assert transaction.validate(state) != ""

    def test_validate_missing_seller(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "Buyer1", "UnknownUser", 1000)
        assert transaction.validate(state) != ""

    def test_validate_insufficient_credit(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 5001)
        assert transaction.validate(state) != ""

    def test_validate_exact_credit(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 5000)
        assert transaction.validate(state) == ""

    def test_validate_buyer_overflow(self, make_state):
        state = make_state()
        state.find_account("Buyer1").credit_cents = 99999999
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 1000)
        assert transaction.validate(state) != ""

    def test_validate_buyer_exact_maximum(self, make_state):
        state = make_state()
        state.find_account("Buyer1").credit_cents = 99998999
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 1000)
        assert transaction.validate(state) == ""


class TestApply:
    """Tests RefundTransaction.apply."""

    def test_apply_transfers_credit_only(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "Buyer1", "Seller1", 1000)
        transaction.apply(state)
        assert state.find_account("Buyer1").credit_cents == 3000
        assert state.find_account("Seller1").credit_cents == 4000
        assert state.collection() == [OwnedGame("Terraria", "Buyer1")]

    def test_apply_missing_buyer_no_change(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "UnknownUser", "Seller1", 1000)
        transaction.apply(state)
        assert state.find_account("Seller1").credit_cents == 5000

    def test_apply_missing_seller_no_change(self, make_state):
        state = make_state()
        transaction = RefundTransaction("05", "Buyer1", "UnknownUser", 1000)
        transaction.apply(state)
        assert state.find_account("Buyer1").credit_cents == 2000
