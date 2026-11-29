"""Unit tests for fileio/master_file_writer.py: MasterFileWriter."""
import pytest

from fileio.master_file_writer import MasterFileWriter
from state.game_listing import GameListing
from state.owned_game import OwnedGame
from state.user_account import UserAccount
from state.user_type import UserType

# Expected lines are spelled out with explicit space counts, following the layouts in the
# design document, so they do not depend on the padding code under test:
#   account     username(15) space type(2) space credit(9)      = 28 characters
#   listing     game(26) space seller(15) space price(6)        = 49 characters
#   collection  game(26) space owner(15)                        = 42 characters
# Files are read back as bytes, so the check also proves every line ends with LF only
# (decision B13) and the file ends with a bare END line (decision B10).


class TestMasterFileWriterWriteAccounts:
    """MasterFileWriter.write_accounts"""

    def test_write_accounts_writes_fixed_width_lines_then_end(self, tmp_path):
        path = tmp_path / "current_users.txt"
        MasterFileWriter().write_accounts(str(path), [
            UserAccount("AdminUser", UserType.ADMIN, 100000),
            # Decision B7: AM is accepted wherever a type is written.
            UserAccount("Manager1", UserType.ACCOUNT_MANAGER, 5),
        ])
        assert path.read_bytes() == (
            b"AdminUser" + b" " * 6 + b" AA 001000.00\n"
            + b"Manager1" + b" " * 7 + b" AM 000000.05\n"
            + b"END\n"
        )

    def test_write_accounts_empty_list_writes_only_end(self, tmp_path):
        path = tmp_path / "current_users.txt"
        MasterFileWriter().write_accounts(str(path), [])
        assert path.read_bytes() == b"END\n"

    def test_write_accounts_value_too_long_raises_and_leaves_file_untouched(self, tmp_path):
        # A 16-character username does not fit the 15-character field. Every line is built
        # before the file is opened, so the existing file keeps its old contents.
        path = tmp_path / "current_users.txt"
        path.write_bytes(b"old contents\n")
        with pytest.raises(ValueError):
            MasterFileWriter().write_accounts(str(path), [
                UserAccount("ABCDEFGHIJKLMNOP", UserType.ADMIN, 100000),
            ])
        assert path.read_bytes() == b"old contents\n"


class TestMasterFileWriterWriteListings:
    """MasterFileWriter.write_listings"""

    def test_write_listings_writes_fixed_width_lines_then_end(self, tmp_path):
        path = tmp_path / "available_games.txt"
        MasterFileWriter().write_listings(str(path), [
            GameListing("Stardew Valley", "Seller1", 5000),
            GameListing("Terraria", "FullUser", 1000),
        ])
        assert path.read_bytes() == (
            b"Stardew Valley" + b" " * 12 + b" Seller1" + b" " * 8 + b" 050.00\n"
            + b"Terraria" + b" " * 18 + b" FullUser" + b" " * 7 + b" 010.00\n"
            + b"END\n"
        )

    def test_write_listings_fields_of_full_width_have_no_padding(self, tmp_path):
        # 26-character game name, 15-character seller and the largest 6-character price.
        path = tmp_path / "available_games.txt"
        MasterFileWriter().write_listings(str(path), [
            GameListing("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "ABCDEFGHIJKLMNO", 99999),
        ])
        assert path.read_bytes() == (
            b"ABCDEFGHIJKLMNOPQRSTUVWXYZ ABCDEFGHIJKLMNO 999.99\n"
            + b"END\n"
        )

    def test_write_listings_empty_list_writes_only_end(self, tmp_path):
        path = tmp_path / "available_games.txt"
        MasterFileWriter().write_listings(str(path), [])
        assert path.read_bytes() == b"END\n"


class TestMasterFileWriterWriteCollection:
    """MasterFileWriter.write_collection"""

    def test_write_collection_writes_fixed_width_lines_then_end(self, tmp_path):
        # The owner is the last field, so its padding runs to the end of the 42-character line.
        path = tmp_path / "game_collection.txt"
        MasterFileWriter().write_collection(str(path), [
            OwnedGame("Terraria", "Buyer1"),
            OwnedGame("Stardew Valley", "FullUser"),
        ])
        assert path.read_bytes() == (
            b"Terraria" + b" " * 18 + b" Buyer1" + b" " * 9 + b"\n"
            + b"Stardew Valley" + b" " * 12 + b" FullUser" + b" " * 7 + b"\n"
            + b"END\n"
        )

    def test_write_collection_empty_list_writes_only_end(self, tmp_path):
        path = tmp_path / "game_collection.txt"
        MasterFileWriter().write_collection(str(path), [])
        assert path.read_bytes() == b"END\n"


class TestMasterFileWriterWriteLines:
    """MasterFileWriter._write_lines"""

    def test_write_lines_writes_each_line_then_end(self, tmp_path):
        path = tmp_path / "master.txt"
        MasterFileWriter()._write_lines(str(path), ["first", "second"])
        assert path.read_bytes() == b"first\nsecond\nEND\n"

    def test_write_lines_creates_missing_folders(self, tmp_path):
        path = tmp_path / "new_folder" / "inner" / "master.txt"
        MasterFileWriter()._write_lines(str(path), ["first"])
        assert path.read_bytes() == b"first\nEND\n"

    def test_write_lines_empty_lines_writes_only_end(self, tmp_path):
        path = tmp_path / "master.txt"
        MasterFileWriter()._write_lines(str(path), [])
        assert path.read_bytes() == b"END\n"

    def test_write_lines_replaces_existing_file(self, tmp_path):
        path = tmp_path / "master.txt"
        path.write_bytes(b"old line one\nold line two\nold line three\nEND\n")
        MasterFileWriter()._write_lines(str(path), ["new"])
        assert path.read_bytes() == b"new\nEND\n"

    def test_write_lines_file_name_without_folder(self, tmp_path, monkeypatch):
        # A bare file name has no folder part, so no folder is created; the file goes in the
        # current directory, which is this test's own temporary folder.
        monkeypatch.chdir(tmp_path)
        MasterFileWriter()._write_lines("master.txt", ["first"])
        assert (tmp_path / "master.txt").read_bytes() == b"first\nEND\n"
