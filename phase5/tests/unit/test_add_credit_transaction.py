"""Statement coverage tests for AddCreditTransaction."""

from transactions.add_credit_transaction import AddCreditTransaction


class TestInit:
    """Tests AddCreditTransaction.__init__."""

    def test_init_stores_fields(self):
        transaction = AddCreditTransaction("06", "Buyer1", 1000)
        assert transaction.record == "06"
        assert transaction._username == "Buyer1"
        assert transaction._amount_cents == 1000


class TestCode:
    """Tests AddCreditTransaction.code."""

    def test_code_returns_06(self):
        transaction = AddCreditTransaction("06", "Buyer1", 1000)
        assert transaction.code() == "06"


class TestValidate:
    """Tests AddCreditTransaction.validate."""

    def test_validate_existing_user(self, make_state):
        state = make_state()
        transaction = AddCreditTransaction("06", "Buyer1", 1000)
        assert transaction.validate(state) == ""

    def test_validate_missing_user(self, make_state):
        state = make_state()
        transaction = AddCreditTransaction("06", "UnknownUser", 1000)
        assert transaction.validate(state) != ""

    def test_validate_balance_overflow(self, make_state):
        state = make_state()
        state.find_account("Buyer1").credit_cents = 99999999
        transaction = AddCreditTransaction("06", "Buyer1", 1000)
        assert transaction.validate(state) != ""

    def test_validate_exact_maximum(self, make_state):
        state = make_state()
        state.find_account("Buyer1").credit_cents = 99998999
        transaction = AddCreditTransaction("06", "Buyer1", 1000)
        assert transaction.validate(state) == ""


class TestApply:
    """Tests AddCreditTransaction.apply."""

    def test_apply_adds_credit(self, make_state):
        state = make_state()
        transaction = AddCreditTransaction("06", "Buyer1", 1000)
        transaction.apply(state)
        assert state.find_account("Buyer1").credit_cents == 3000
        assert state.find_account("Seller1").credit_cents == 5000
