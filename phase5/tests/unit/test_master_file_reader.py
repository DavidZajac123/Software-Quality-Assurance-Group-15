"""Unit tests for fileio/master_file_reader.py: MasterFileReader."""
import errno
import os

import pytest

from fileio.master_file_reader import MasterFileReader
from state.game_listing import GameListing
from state.owned_game import OwnedGame
from state.user_account import UserAccount
from state.user_type import UserType
from utilities.fatal_input_error import FatalInputError

# The error checks below assert the parts a description must carry (line number, record kind,
# widths, column, the offending value, END) rather than the exact sentence, because the design
# document does not prescribe the wording.


# Builders for one fixed-width record line, following the layouts in the design document:
#   account     username(15) space type(2) space credit(9)      = 28 characters
#   listing     game(26) space seller(15) space price(6)        = 49 characters
#   collection  game(26) space owner(15)                        = 42 characters
def account_line(username, type_code, credit):
    return f"{username:<15} {type_code} {credit}"


def listing_line(game, seller, price):
    return f"{game:<26} {seller:<15} {price}"


def collection_line(game, owner):
    return f"{game:<26} {owner:<15}"


class TestMasterFileReaderReadAccounts:
    """MasterFileReader.read_accounts"""

    def test_read_accounts_valid_lines_become_user_accounts(self, write_text):
        path = write_text("current_users.txt",
                          account_line("AdminUser", "AA", "001000.00") + "\n"
                          + account_line("Buyer1", "BS", "000020.50") + "\n"
                          + "END\n")
        assert MasterFileReader().read_accounts(path) == [
            UserAccount("AdminUser", UserType.ADMIN, 100000),
            UserAccount("Buyer1", UserType.BUY_STANDARD, 2050),
        ]

    def test_read_accounts_account_manager_type_is_accepted(self, write_text):
        # Decision B7: AM (client change of 10 November 2026) is accepted wherever a type is read.
        path = write_text("current_users.txt",
                          account_line("Manager1", "AM", "000000.00") + "\nEND\n")
        assert MasterFileReader().read_accounts(path) == [
            UserAccount("Manager1", UserType.ACCOUNT_MANAGER, 0),
        ]

    def test_read_accounts_end_only_returns_empty_list(self, write_text):
        path = write_text("current_users.txt", "END\n")
        assert MasterFileReader().read_accounts(path) == []

    def test_read_accounts_wrong_line_width_raises_fatal_input_error(self, write_text):
        # Credit field one character short: 27 characters instead of 28.
        path = write_text("current_users.txt",
                          account_line("AdminUser", "AA", "01000.00") + "\nEND\n")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader().read_accounts(path)
        assert caught.value.file_name == path
        description = caught.value.description
        assert description.startswith("line 1:")
        assert "account" in description
        assert "27" in description and "28" in description

    def test_read_accounts_unknown_type_code_raises_fatal_input_error(self, write_text):
        path = write_text("current_users.txt",
                          account_line("AdminUser", "XX", "001000.00") + "\nEND\n")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader().read_accounts(path)
        assert caught.value.file_name == path
        description = caught.value.description
        assert description.startswith("line 1:")
        assert "type" in description
        assert "'XX'" in description

    def test_read_accounts_invalid_credit_reports_its_line_number(self, write_text):
        # Money fields are zero-filled, so a space-padded credit on line 2 is malformed.
        path = write_text("current_users.txt",
                          account_line("AdminUser", "AA", "001000.00") + "\n"
                          + account_line("Buyer1", "BS", "    20.00") + "\n"
                          + "END\n")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader().read_accounts(path)
        assert caught.value.file_name == path
        description = caught.value.description
        assert description.startswith("line 2:")
        assert "money" in description
        assert "'    20.00'" in description


class TestMasterFileReaderReadListings:
    """MasterFileReader.read_listings"""

    def test_read_listings_valid_lines_become_game_listings(self, write_text):
        path = write_text("available_games.txt",
                          listing_line("Stardew Valley", "Seller1", "050.00") + "\n"
                          + listing_line("Terraria", "FullUser", "010.00") + "\n"
                          + "END\n")
        assert MasterFileReader().read_listings(path) == [
            GameListing("Stardew Valley", "Seller1", 5000),
            GameListing("Terraria", "FullUser", 1000),
        ]

    def test_read_listings_missing_separator_raises_fatal_input_error(self, write_text):
        # A 27-character game name runs into the separator column; the line is still 49 long.
        line = "ABCDEFGHIJKLMNOPQRSTUVWXYZA" + f"{'Seller1':<15} 050.00"
        path = write_text("available_games.txt", line + "\nEND\n")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader().read_listings(path)
        assert caught.value.file_name == path
        description = caught.value.description
        assert description.startswith("line 1:")
        assert "game" in description
        assert "column 27" in description

    def test_read_listings_invalid_price_raises_fatal_input_error(self, write_text):
        # Right width, but one decimal place instead of two.
        path = write_text("available_games.txt",
                          listing_line("Terraria", "FullUser", "0010.0") + "\nEND\n")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader().read_listings(path)
        assert caught.value.file_name == path
        description = caught.value.description
        assert description.startswith("line 1:")
        assert "money" in description
        assert "'0010.0'" in description


class TestMasterFileReaderReadCollection:
    """MasterFileReader.read_collection"""

    def test_read_collection_valid_lines_become_owned_games(self, write_text):
        path = write_text("game_collection.txt",
                          collection_line("Terraria", "Buyer1") + "\n"
                          + collection_line("Stardew Valley", "FullUser") + "\n"
                          + "END\n")
        assert MasterFileReader().read_collection(path) == [
            OwnedGame("Terraria", "Buyer1"),
            OwnedGame("Stardew Valley", "FullUser"),
        ]

    def test_read_collection_missing_separator_raises_fatal_input_error(self, write_text):
        line = "ABCDEFGHIJKLMNOPQRSTUVWXYZA" + f"{'Buyer1':<15}"
        path = write_text("game_collection.txt", line + "\nEND\n")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader().read_collection(path)
        assert caught.value.file_name == path
        description = caught.value.description
        assert description.startswith("line 1:")
        assert "collection" in description
        assert "column 27" in description


class TestMasterFileReaderReadLines:
    """MasterFileReader._read_lines"""

    def test_read_lines_lf_file_returns_lines_before_end(self, write_text):
        path = write_text("master.txt", "first\nsecond\nEND\n")
        assert MasterFileReader()._read_lines(path) == ["first", "second"]

    def test_read_lines_crlf_endings_are_removed(self, write_text):
        # Decision B13: input lines may end with LF or CRLF.
        path = write_text("master.txt", "first\r\nsecond\r\nEND\r\n")
        assert MasterFileReader()._read_lines(path) == ["first", "second"]

    def test_read_lines_end_padded_with_spaces_is_accepted(self, write_text):
        # Decision B10: END may be padded with spaces to the record width (28 for accounts).
        path = write_text("master.txt", "first\n" + "END".ljust(28) + "\n")
        assert MasterFileReader()._read_lines(path) == ["first"]

    def test_read_lines_end_only_returns_empty_list(self, write_text):
        path = write_text("master.txt", "END\n")
        assert MasterFileReader()._read_lines(path) == []

    def test_read_lines_end_without_final_line_ending(self, write_text):
        path = write_text("master.txt", "first\nEND")
        assert MasterFileReader()._read_lines(path) == ["first"]

    def test_read_lines_lines_after_end_are_not_returned(self, write_text):
        # Extra interface/robustness case, not a specification requirement: the design document
        # describes the method as returning "the lines before the END line".
        path = write_text("master.txt", "first\nEND\nafter\n")
        assert MasterFileReader()._read_lines(path) == ["first"]

    def test_read_lines_missing_file_raises_fatal_input_error(self, tmp_path):
        path = str(tmp_path / "does_not_exist.txt")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader()._read_lines(path)
        assert caught.value.file_name == path
        # The description carries the operating system's reason.
        assert os.strerror(errno.ENOENT) in caught.value.description

    def test_read_lines_invalid_utf8_raises_fatal_input_error(self, tmp_path):
        path = tmp_path / "master.txt"
        path.write_bytes(b"caf\xe9\nEND\n")  # \xe9 is Latin-1 for e-acute, not valid UTF-8
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader()._read_lines(str(path))
        assert caught.value.file_name == str(path)
        assert "text" in caught.value.description

    def test_read_lines_without_end_raises_fatal_input_error(self, write_text):
        path = write_text("master.txt", "first\nsecond\n")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader()._read_lines(path)
        assert caught.value.file_name == path
        assert "END" in caught.value.description

    def test_read_lines_empty_file_raises_fatal_input_error(self, write_text):
        path = write_text("master.txt", "")
        with pytest.raises(FatalInputError) as caught:
            MasterFileReader()._read_lines(path)
        assert caught.value.file_name == path
        assert "END" in caught.value.description


class TestMasterFileReaderCheckLayout:
    """MasterFileReader._check_layout"""

    # Separator positions of an account line (0-based): after username and after type.
    ACCOUNT_SEPARATORS = (15, 18)

    def test_check_layout_correct_line_returns_none(self):
        line = account_line("AdminUser", "AA", "001000.00")
        assert MasterFileReader._check_layout(line, "account", 28, self.ACCOUNT_SEPARATORS) is None

    def test_check_layout_short_line_raises_value_error(self):
        with pytest.raises(ValueError, match=r"account.*\b27\b.*\b28\b"):
            MasterFileReader._check_layout("x" * 27, "account", 28, self.ACCOUNT_SEPARATORS)

    def test_check_layout_long_line_raises_value_error(self):
        with pytest.raises(ValueError, match=r"account.*\b29\b.*\b28\b"):
            MasterFileReader._check_layout("x" * 29, "account", 28, self.ACCOUNT_SEPARATORS)

    def test_check_layout_first_separator_missing_raises_value_error(self):
        line = "AdminUser      XAA 001000.00"  # column 16 holds X instead of a space
        with pytest.raises(ValueError, match=r"account.*column 16\b"):
            MasterFileReader._check_layout(line, "account", 28, self.ACCOUNT_SEPARATORS)

    def test_check_layout_later_separator_missing_raises_value_error(self):
        line = "AdminUser       AAX001000.00"  # column 16 is correct, column 19 holds X
        with pytest.raises(ValueError, match=r"account.*column 19\b"):
            MasterFileReader._check_layout(line, "account", 28, self.ACCOUNT_SEPARATORS)
