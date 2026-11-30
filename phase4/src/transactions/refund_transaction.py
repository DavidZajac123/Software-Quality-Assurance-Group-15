"""Transaction 05: refund credit from a seller to a buyer."""
from __future__ import annotations

from state.system_state import SystemState
from transactions.transaction import Transaction


class RefundTransaction(Transaction):
    """Record 05: moves an amount of credit from the seller's account to the buyer's account, provided the seller's balance cannot go negative (business constraint); the collection is left unchanged until open question R4 is answered."""

    CODE = "05"

    def __init__(self, record: str, buyer: str, seller: str, amount_cents: int) -> None:
        """Keeps the record, the buyer's and seller's usernames and the amount in cents."""
        super().__init__(record)
        self._buyer = buyer
        self._seller = seller
        self._amount_cents = amount_cents

    def code(self) -> str:
        """Returns "05"."""
        return self.CODE

    def validate(self, state: SystemState) -> str:
        """Validates both accounts, sufficient seller credit and the buyer's maximum balance."""
        buyer_account = state.find_account(self._buyer)
        if buyer_account is None:
            return f"Buyer '{self._buyer}' does not exist."

        seller_account = state.find_account(self._seller)
        if seller_account is None:
            return f"Seller '{self._seller}' does not exist."

        if seller_account.credit_cents < self._amount_cents:
            return f"Seller '{self._seller}' credit is less than the amount of the game."

        if buyer_account.credit_cents + self._amount_cents > 99999999:
            return f"Buyer '{self._buyer}' would exceed the maximum account balance."

        return ""

    def apply(self, state: SystemState) -> None:
        """Subtracts the amount from the seller and adds it to the buyer."""
        if state.find_account(self._buyer) is None or state.find_account(self._seller) is None:
            return
        state.change_credit(self._seller, -self._amount_cents)
        state.change_credit(self._buyer, self._amount_cents)
