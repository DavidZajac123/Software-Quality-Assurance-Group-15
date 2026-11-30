"""Statement coverage unit tests for Transaction."""

import pytest

from transactions.transaction import Transaction
from transactions.end_of_session_transaction import EndOfSessionTransaction


class TestInit:
    """Tests the initialization of a transaction."""

    def test_init_stores_record(self):
        transaction = EndOfSessionTransaction("00")

        assert transaction.record == "00"

    def test_init_preserves_record_spacing(self):
        record = "00" + " " * 29
        transaction = EndOfSessionTransaction(record)

        assert transaction.record == record

    def test_init_abstract_class_raises_type_error(self):
        with pytest.raises(TypeError):
            Transaction("00")


class TestRecord:
    """Tests retrieving the original transaction record."""

    def test_record_returns_original_record(self):
        transaction = EndOfSessionTransaction("00")

        assert transaction.record == "00"

    def test_record_preserves_trailing_spaces(self):
        record = "00" + " " * 29
        transaction = EndOfSessionTransaction(record)

        assert transaction.record == record