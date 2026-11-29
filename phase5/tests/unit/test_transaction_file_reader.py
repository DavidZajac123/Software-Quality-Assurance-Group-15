"""Unit tests for fileio/transaction_file_reader.py: TransactionFileReader."""
import errno
import os

import pytest

from fileio.transaction_file_reader import TransactionFileReader
from state.user_type import UserType
from transactions.add_credit_transaction import AddCreditTransaction
from transactions.buy_transaction import BuyTransaction
from transactions.create_transaction import CreateTransaction
from transactions.delete_transaction import DeleteTransaction
from transactions.end_of_session_transaction import EndOfSessionTransaction
from transactions.refund_transaction import RefundTransaction
from transactions.sell_transaction import SellTransaction
from utilities.fatal_input_error import FatalInputError

# Builders for one daily transaction record, following the layouts in the design document.
# The code and every field except the last are followed by one separator space.
#   01, 02, 06, 00  code(2) username(15) type(2) credit(9)          = 31 characters
#   03              code(2) game(26) seller(15) price(6)            = 52 characters
#   04              code(2) game(26) seller(15) buyer(15) price(6)  = 68 characters
#   05              code(2) buyer(15) seller(15) amount(9)          = 44 characters
# Error checks assert the parts a description must carry (line number, column, widths, the
# offending code) rather than the exact sentence, because the design does not prescribe it.
# The parsed fields are private attributes of the transaction classes; reading them here is
# deliberate white-box checking of what the parser extracted.


def user_record(code, username, type_code, credit):
    return f"{code} {username:<15} {type_code:<2} {credit}"


def sell_record(game, seller, price):
    return f"03 {game:<26} {seller:<15} {price}"


def buy_record(game, seller, buyer, price):
    return f"04 {game:<26} {seller:<15} {buyer:<15} {price}"


def refund_record(buyer, seller, amount):
    return f"05 {buyer:<15} {seller:<15} {amount}"


def replace_at(line, index, char):
    """Returns line with the character at 0-based index (column index + 1) replaced."""
    return line[:index] + char + line[index + 1:]


class TestTransactionFileReaderRead:
    """TransactionFileReader.read"""

    def test_read_valid_file_returns_transactions_in_file_order(self, write_text):
        # Two Front End sessions merged, ending with the empty daily file (a lone 00 line).
        lines = [
            user_record("06", "FullUser", "", "000100.00"),
            sell_record("Portal", "FullUser", "020.00"),
            user_record("00", "", "", "000000.00"),
            buy_record("Minecraft", "Seller1", "Buyer1", "050.00"),
            "00",
        ]
        path = write_text("daily.txt", "\n".join(lines) + "\n")
        transactions = TransactionFileReader().read(path)
        assert [type(t) for t in transactions] == [
            AddCreditTransaction, SellTransaction, EndOfSessionTransaction,
            BuyTransaction, EndOfSessionTransaction,
        ]
        assert [t.record for t in transactions] == lines

    def test_read_crlf_line_endings_are_removed(self, write_text):
        # Decision B13: input lines may end with LF or CRLF.
        line = user_record("06", "FullUser", "", "000100.00")
        path = write_text("daily.txt", line + "\r\n00\r\n")
        assert [t.record for t in TransactionFileReader().read(path)] == [line, "00"]

    def test_read_lone_00_is_the_empty_daily_file(self, write_text):
        path = write_text("daily.txt", "00\n")
        transactions = TransactionFileReader().read(path)
        assert len(transactions) == 1
        assert isinstance(transactions[0], EndOfSessionTransaction)
        assert transactions[0].record == "00"

    def test_read_without_final_line_ending(self, write_text):
        path = write_text("daily.txt", "00")
        assert [t.record for t in TransactionFileReader().read(path)] == ["00"]

    def test_read_missing_file_raises_fatal_input_error(self, tmp_path):
        path = str(tmp_path / "does_not_exist.txt")
        with pytest.raises(FatalInputError) as caught:
            TransactionFileReader().read(path)
        assert caught.value.file_name == path
        assert os.strerror(errno.ENOENT) in caught.value.description

    def test_read_invalid_utf8_raises_fatal_input_error(self, tmp_path):
        path = tmp_path / "daily.txt"
        path.write_bytes(b"03 caf\xe9\n00\n")  # \xe9 is Latin-1 for e-acute, not valid UTF-8
        with pytest.raises(FatalInputError) as caught:
            TransactionFileReader().read(str(path))
        assert caught.value.file_name == str(path)
        assert "text" in caught.value.description

    def test_read_malformed_line_reports_its_line_number(self, write_text):
        path = write_text("daily.txt",
                          user_record("06", "FullUser", "", "000100.00") + "\n"
                          + user_record("99", "FullUser", "", "000100.00") + "\n"
                          + "00\n")
        with pytest.raises(FatalInputError) as caught:
            TransactionFileReader().read(path)
        assert caught.value.file_name == path
        assert caught.value.description.startswith("line 2:")
        assert "'99'" in caught.value.description

    def test_read_blank_line_is_fatal(self, write_text):
        # A blank line is not a record of any kind, so it is a malformed line (decision B4).
        path = write_text("daily.txt", user_record("06", "FullUser", "", "000100.00") + "\n\n00\n")
        with pytest.raises(FatalInputError) as caught:
            TransactionFileReader().read(path)
        assert caught.value.file_name == path
        assert caught.value.description.startswith("line 2:")

    def test_read_last_transaction_not_00_raises_fatal_input_error(self, write_text):
        # Decision B4: the merged file must end with a 00 transaction.
        path = write_text("daily.txt", "00\n" + user_record("06", "FullUser", "", "000100.00") + "\n")
        with pytest.raises(FatalInputError) as caught:
            TransactionFileReader().read(path)
        assert caught.value.file_name == path
        assert "00" in caught.value.description

    def test_read_empty_file_raises_fatal_input_error(self, write_text):
        path = write_text("daily.txt", "")
        with pytest.raises(FatalInputError) as caught:
            TransactionFileReader().read(path)
        assert caught.value.file_name == path
        assert "00" in caught.value.description


class TestTransactionFileReaderParse:
    """TransactionFileReader._parse"""

    @pytest.mark.parametrize("line, expected_class", [
        ("00", EndOfSessionTransaction),
        (user_record("01", "NewUser", "FS", "000000.00"), CreateTransaction),
        (user_record("02", "Buyer1", "", "000000.00"), DeleteTransaction),
        (sell_record("Portal", "FullUser", "020.00"), SellTransaction),
        (buy_record("Minecraft", "Seller1", "Buyer1", "050.00"), BuyTransaction),
        (refund_record("Buyer1", "Seller1", "000030.00"), RefundTransaction),
        (user_record("06", "FullUser", "", "000100.00"), AddCreditTransaction),
    ])
    def test_parse_dispatches_each_code_to_its_parser(self, line, expected_class):
        transaction = TransactionFileReader()._parse(line)
        assert type(transaction) is expected_class
        assert transaction.record == line

    def test_parse_unknown_code_raises_value_error(self):
        with pytest.raises(ValueError, match="'99'"):
            TransactionFileReader()._parse(user_record("99", "FullUser", "", "000100.00"))

    @pytest.mark.parametrize("line", ["0", ""])
    def test_parse_line_too_short_for_a_code_raises_value_error(self, line):
        with pytest.raises(ValueError, match=repr(line)):
            TransactionFileReader()._parse(line)

    def test_parse_layout_error_from_a_parser_propagates(self):
        # A known code whose record is too short: the parser's ValueError reaches the caller.
        with pytest.raises(ValueError, match=r"\b30\b.*\b31\b"):
            TransactionFileReader()._parse(user_record("06", "FullUser", "", "000100.00")[:-1])


class TestTransactionFileReaderParseCreate:
    """TransactionFileReader._parse_create"""

    def test_parse_create_reads_username_and_type(self):
        line = user_record("01", "NewUser", "FS", "000000.00")
        transaction = TransactionFileReader()._parse_create(line)
        assert isinstance(transaction, CreateTransaction)
        assert transaction.record == line
        assert transaction._username == "NewUser"
        assert transaction._user_type is UserType.FULL_STANDARD

    def test_parse_create_account_manager_type_is_accepted(self):
        # Decision B7: AM is accepted wherever a type is read.
        transaction = TransactionFileReader()._parse_create(user_record("01", "Manager1", "AM", "000000.00"))
        assert transaction._user_type is UserType.ACCOUNT_MANAGER

    def test_parse_create_unknown_type_raises_value_error(self):
        with pytest.raises(ValueError, match="'XX'"):
            TransactionFileReader()._parse_create(user_record("01", "NewUser", "XX", "000000.00"))

    def test_parse_create_missing_separator_raises_value_error(self):
        line = replace_at(user_record("01", "NewUser", "FS", "000000.00"), 21, "X")
        with pytest.raises(ValueError, match=r"column 22\b"):
            TransactionFileReader()._parse_create(line)


class TestTransactionFileReaderParseDelete:
    """TransactionFileReader._parse_delete"""

    def test_parse_delete_reads_username(self):
        # Our Front End leaves the type blank and writes 000000.00.
        line = user_record("02", "Buyer1", "", "000000.00")
        transaction = TransactionFileReader()._parse_delete(line)
        assert isinstance(transaction, DeleteTransaction)
        assert transaction.record == line
        assert transaction._username == "Buyer1"

    def test_parse_delete_type_and_credit_fields_are_ignored(self):
        # Decisions B11 and B12: Front End B writes the type and the deleted user's balance;
        # only the username is used.
        transaction = TransactionFileReader()._parse_delete(user_record("02", "Buyer1", "BS", "000020.00"))
        assert transaction._username == "Buyer1"

    def test_parse_delete_missing_separator_raises_value_error(self):
        line = replace_at(user_record("02", "Buyer1", "", "000000.00"), 18, "X")
        with pytest.raises(ValueError, match=r"column 19\b"):
            TransactionFileReader()._parse_delete(line)


class TestTransactionFileReaderParseSell:
    """TransactionFileReader._parse_sell"""

    def test_parse_sell_reads_game_seller_and_price(self):
        line = sell_record("Stardew Valley", "FullUser", "020.00")
        transaction = TransactionFileReader()._parse_sell(line)
        assert isinstance(transaction, SellTransaction)
        assert transaction.record == line
        assert transaction._game_name == "Stardew Valley"
        assert transaction._seller == "FullUser"
        assert transaction._price_cents == 2000

    def test_parse_sell_missing_separator_raises_value_error(self):
        line = replace_at(sell_record("Portal", "FullUser", "020.00"), 45, "X")
        with pytest.raises(ValueError, match=r"column 46\b"):
            TransactionFileReader()._parse_sell(line)


class TestTransactionFileReaderParseBuy:
    """TransactionFileReader._parse_buy"""

    def test_parse_buy_reads_game_seller_buyer_and_price(self):
        line = buy_record("Minecraft", "Seller1", "Buyer1", "050.00")
        transaction = TransactionFileReader()._parse_buy(line)
        assert isinstance(transaction, BuyTransaction)
        assert transaction.record == line
        assert transaction._game_name == "Minecraft"
        assert transaction._seller == "Seller1"
        assert transaction._buyer == "Buyer1"
        assert transaction._price_cents == 5000

    def test_parse_buy_missing_separator_raises_value_error(self):
        line = replace_at(buy_record("Minecraft", "Seller1", "Buyer1", "050.00"), 61, "X")
        with pytest.raises(ValueError, match=r"column 62\b"):
            TransactionFileReader()._parse_buy(line)


class TestTransactionFileReaderParseRefund:
    """TransactionFileReader._parse_refund"""

    def test_parse_refund_reads_buyer_seller_and_amount(self):
        line = refund_record("Buyer1", "Seller1", "000030.00")
        transaction = TransactionFileReader()._parse_refund(line)
        assert isinstance(transaction, RefundTransaction)
        assert transaction.record == line
        assert transaction._buyer == "Buyer1"
        assert transaction._seller == "Seller1"
        assert transaction._amount_cents == 3000

    def test_parse_refund_missing_separator_raises_value_error(self):
        line = replace_at(refund_record("Buyer1", "Seller1", "000030.00"), 34, "X")
        with pytest.raises(ValueError, match=r"column 35\b"):
            TransactionFileReader()._parse_refund(line)


class TestTransactionFileReaderParseAddCredit:
    """TransactionFileReader._parse_add_credit"""

    def test_parse_add_credit_reads_username_and_amount(self):
        # Decision B9: the credit field is the amount added. Our Front End leaves the type blank.
        line = user_record("06", "FullUser", "", "000100.00")
        transaction = TransactionFileReader()._parse_add_credit(line)
        assert isinstance(transaction, AddCreditTransaction)
        assert transaction.record == line
        assert transaction._username == "FullUser"
        assert transaction._amount_cents == 10000

    def test_parse_add_credit_type_field_is_ignored(self):
        # Decision B11: Front End B writes the account type; it is not used.
        transaction = TransactionFileReader()._parse_add_credit(user_record("06", "FullUser", "FS", "000100.00"))
        assert transaction._username == "FullUser"
        assert transaction._amount_cents == 10000

    def test_parse_add_credit_missing_separator_raises_value_error(self):
        line = replace_at(user_record("06", "FullUser", "", "000100.00"), 21, "X")
        with pytest.raises(ValueError, match=r"column 22\b"):
            TransactionFileReader()._parse_add_credit(line)


class TestTransactionFileReaderParseEndOfSession:
    """TransactionFileReader._parse_end_of_session"""

    def test_parse_end_of_session_bare_00(self):
        transaction = TransactionFileReader()._parse_end_of_session("00")
        assert isinstance(transaction, EndOfSessionTransaction)
        assert transaction.record == "00"

    def test_parse_end_of_session_long_form_with_blank_fields(self):
        # Our Front End writes the 31-character form with blank username and type.
        line = user_record("00", "", "", "000000.00")
        transaction = TransactionFileReader()._parse_end_of_session(line)
        assert isinstance(transaction, EndOfSessionTransaction)
        assert transaction.record == line

    def test_parse_end_of_session_long_form_field_values_are_ignored(self):
        # Decision B11: Front End B fills the fields; only the layout is checked.
        line = user_record("00", "FullUser", "FS", "000100.00")
        assert TransactionFileReader()._parse_end_of_session(line).record == line

    def test_parse_end_of_session_long_form_wrong_width_raises_value_error(self):
        line = user_record("00", "", "", "000000.00")[:-1]  # 30 characters
        with pytest.raises(ValueError, match=r"\b30\b.*\b31\b"):
            TransactionFileReader()._parse_end_of_session(line)


class TestTransactionFileReaderCheckLayout:
    """TransactionFileReader._check_layout"""

    # A 05 record: 44 characters, separators after the buyer (index 18) and the seller (index 34);
    # the separator after the code (index 2) is always checked.
    REFUND_LINE = refund_record("Buyer1", "Seller1", "000030.00")
    REFUND_SEPARATORS = (18, 34)

    def test_check_layout_correct_line_returns_none(self):
        assert TransactionFileReader._check_layout(self.REFUND_LINE, 44, self.REFUND_SEPARATORS) is None

    def test_check_layout_wrong_width_raises_value_error(self):
        with pytest.raises(ValueError, match=r"\b43\b.*\b44\b"):
            TransactionFileReader._check_layout(self.REFUND_LINE[:-1], 44, self.REFUND_SEPARATORS)

    def test_check_layout_missing_space_after_code_raises_value_error(self):
        line = replace_at(self.REFUND_LINE, 2, "X")
        with pytest.raises(ValueError, match=r"column 3\b"):
            TransactionFileReader._check_layout(line, 44, self.REFUND_SEPARATORS)

    def test_check_layout_later_separator_missing_raises_value_error(self):
        line = replace_at(self.REFUND_LINE, 34, "X")
        with pytest.raises(ValueError, match=r"column 35\b"):
            TransactionFileReader._check_layout(line, 44, self.REFUND_SEPARATORS)


class TestTransactionFileReaderText:
    """TransactionFileReader._text"""

    def test_text_returns_field_without_trailing_padding(self):
        line = refund_record("Buyer1", "Seller1", "000030.00")
        assert TransactionFileReader._text(line, 3, 15) == "Buyer1"


class TestTransactionFileReaderMoney:
    """TransactionFileReader._money"""

    def test_money_zero_filled_field_returns_cents(self):
        line = user_record("06", "FullUser", "", "000100.00")
        assert TransactionFileReader._money(line, 22, 9) == 10000

    def test_money_space_padded_field_is_rejected(self):
        # The field is sliced without stripping, so space padding is not accepted.
        line = user_record("06", "FullUser", "", "   100.00")
        with pytest.raises(ValueError, match=r"'   100\.00'"):
            TransactionFileReader._money(line, 22, 9)
