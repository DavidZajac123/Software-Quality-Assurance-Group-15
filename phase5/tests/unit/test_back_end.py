"""Unit tests for control/back_end.py: BackEnd."""
from pathlib import Path

from control.back_end import BackEnd, EXIT_FATAL, EXIT_OK
from control.file_set import FileSet
from fileio.master_file_reader import MasterFileReader
from fileio.master_file_writer import MasterFileWriter
from fileio.transaction_file_reader import TransactionFileReader
from state.user_type import UserType
from utilities.error_log import ErrorLog

SAMPLE_DATA = Path(__file__).resolve().parents[3] / "phase4" / "sample_data"

# Expected new master files for the sample data: the README smoke-run oracle, in the specification's layout.
NEW_USERS = ["AdminUser       AA 001000.00", "FullUser        FS 000200.00",
             "Buyer1          BS 000050.00", "NewUser         FS 000000.00", "END"]
NEW_GAMES = ["Terraria                   FullUser        010.00",
             "Portal                     FullUser        020.00", "END"]
NEW_COLLECTION = ["Terraria                   Buyer1         ", "END"]


def sample_files(tmp_path, users=None, transactions=None):
    """Returns a FileSet that reads the phase4 sample data (or the given users or transaction file
    instead) and writes the three new master files into this test's temporary folder."""
    return FileSet(
        users or str(SAMPLE_DATA / "current_users.txt"),
        str(SAMPLE_DATA / "available_games.txt"),
        str(SAMPLE_DATA / "game_collection.txt"),
        transactions or str(SAMPLE_DATA / "merged_daily_transactions.txt"),
        str(tmp_path / "new_users.txt"),
        str(tmp_path / "new_games.txt"),
        str(tmp_path / "new_collection.txt"),
    )


def read_lines(file_name):
    """Returns the lines of a written file without their line endings."""
    return Path(file_name).read_text(encoding="utf-8").splitlines()


def no_new_files(files):
    """True when none of the three new master files exists."""
    return not any(Path(name).exists() for name in (files.new_users, files.new_games, files.new_collection))


class TestBackEndInit:
    """Statement coverage for BackEnd.__init__."""

    def test_keeps_files_and_log_and_creates_readers_and_writer(self, tmp_path):
        files, log = sample_files(tmp_path), ErrorLog()
        backend = BackEnd(files, log)
        assert backend._files is files
        assert backend._error_log is log
        assert isinstance(backend._master_reader, MasterFileReader)
        assert isinstance(backend._transaction_reader, TransactionFileReader)
        assert isinstance(backend._master_writer, MasterFileWriter)


class TestBackEndLoadState:
    """Statement coverage for BackEnd._load_state."""

    def test_reads_the_three_old_master_files(self, tmp_path):
        state = BackEnd(sample_files(tmp_path), ErrorLog())._load_state()
        assert [(a.username, a.user_type, a.credit_cents) for a in state.accounts()] == [
            ("AdminUser", UserType.ADMIN, 100000), ("FullUser", UserType.FULL_STANDARD, 10000),
            ("Seller1", UserType.SELL_STANDARD, 5000), ("Buyer1", UserType.BUY_STANDARD, 2000)]
        assert [(g.game_name, g.seller, g.price_cents) for g in state.listings()] == [
            ("Minecraft", "Seller1", 5000), ("Terraria", "FullUser", 1000)]
        assert [(o.game_name, o.owner) for o in state.collection()] == [("Terraria", "Buyer1")]


class TestBackEndWriteState:
    """Statement coverage for BackEnd._write_state."""

    def test_writes_the_three_new_master_files(self, tmp_path, make_state):
        files = sample_files(tmp_path)
        BackEnd(files, ErrorLog())._write_state(make_state())
        assert read_lines(files.new_users) == [
            "AdminUser       AA 001000.00", "FullUser        FS 000100.00",
            "Seller1         SS 000050.00", "Buyer1          BS 000020.00", "END"]
        assert read_lines(files.new_games) == [
            "Minecraft                  Seller1         050.00",
            "Terraria                   FullUser        010.00", "END"]
        assert read_lines(files.new_collection) == ["Terraria                   Buyer1         ", "END"]


class TestBackEndRun:
    """Statement coverage for BackEnd.run: the normal path and the fatal-error path."""

    def test_normal_run_returns_ok_and_writes_the_new_files(self, tmp_path, capsys):
        files = sample_files(tmp_path)
        assert BackEnd(files, ErrorLog()).run() == EXIT_OK
        errors = capsys.readouterr().out.splitlines()
        assert len(errors) == 2
        assert all(line.startswith("ERROR: Failed constraint: ") for line in errors)
        assert read_lines(files.new_users) == NEW_USERS
        assert read_lines(files.new_games) == NEW_GAMES
        assert read_lines(files.new_collection) == NEW_COLLECTION

    def test_fatal_error_in_a_master_file_returns_fatal_and_writes_nothing(self, tmp_path, capsys, write_text):
        users = write_text("users.txt", "AdminUser       AA 001000.00\n")  # no END line: fatal (B4)
        files = sample_files(tmp_path, users=users)
        assert BackEnd(files, ErrorLog()).run() == EXIT_FATAL
        out = capsys.readouterr().out
        assert out.startswith("ERROR: Fatal input error: ")
        assert f"(file: {users})" in out
        assert no_new_files(files)

    def test_fatal_error_in_the_transaction_file_returns_fatal_and_writes_nothing(self, tmp_path, capsys, write_text):
        transactions = write_text("transactions.txt", "99 unknown code\n")  # bad record: fatal (B4)
        files = sample_files(tmp_path, transactions=transactions)
        assert BackEnd(files, ErrorLog()).run() == EXIT_FATAL
        out = capsys.readouterr().out
        assert out.startswith("ERROR: Fatal input error: ")
        assert f"(file: {transactions})" in out
        assert no_new_files(files)


class StubTransaction:
    """Stands in for a real transaction so _apply_all is tested on its own: validate returns the
    failure text it was given ("" means it passes) and apply records that it ran."""

    def __init__(self, record, failure=""):
        self.record = record
        self.failure = failure
        self.applied = False

    def validate(self, state):
        return self.failure

    def apply(self, state):
        self.applied = True


def passing(record):
    """A transaction that passes validate."""
    return StubTransaction(record)


def failing(record):
    """A transaction that fails validate with the text 'rejected'."""
    return StubTransaction(record, "rejected")


def error_line(record):
    """The line ErrorLog prints for a failing stub (README decision B2)."""
    return f"ERROR: Failed constraint: rejected (transaction: {record})"


class TestBackEndApplyAllPaths:
    """Path coverage for BackEnd._apply_all (report Section 3): every path with the loop run 0, 1
    and 2 times, plus one run of M (many) times, following the course's loop rule (0, 1, 2, M).
    F = the transaction fails validate, P = it passes.
    """

    def apply_all(self, tmp_path, make_state, transactions):
        """Runs _apply_all on the transactions and returns the error log it used."""
        log = ErrorLog()
        BackEnd(sample_files(tmp_path), log)._apply_all(transactions, make_state())
        return log

    def test_path_1_no_transactions(self, tmp_path, make_state, capsys):
        log = self.apply_all(tmp_path, make_state, [])
        assert log.count() == 0
        assert capsys.readouterr().out == ""

    def test_path_2_one_failing(self, tmp_path, make_state, capsys):
        t1 = failing("T1")
        log = self.apply_all(tmp_path, make_state, [t1])
        assert not t1.applied
        assert log.count() == 1
        assert capsys.readouterr().out.splitlines() == [error_line("T1")]

    def test_path_3_one_passing(self, tmp_path, make_state, capsys):
        t1 = passing("T1")
        log = self.apply_all(tmp_path, make_state, [t1])
        assert t1.applied
        assert log.count() == 0
        assert capsys.readouterr().out == ""

    def test_path_4_failing_then_failing(self, tmp_path, make_state, capsys):
        t1, t2 = failing("T1"), failing("T2")
        log = self.apply_all(tmp_path, make_state, [t1, t2])
        assert not t1.applied and not t2.applied
        assert log.count() == 2
        assert capsys.readouterr().out.splitlines() == [error_line("T1"), error_line("T2")]

    def test_path_5_failing_then_passing(self, tmp_path, make_state, capsys):
        t1, t2 = failing("T1"), passing("T2")
        log = self.apply_all(tmp_path, make_state, [t1, t2])
        assert not t1.applied and t2.applied  # the batch continues after a failure (B2)
        assert log.count() == 1
        assert capsys.readouterr().out.splitlines() == [error_line("T1")]

    def test_path_6_passing_then_failing(self, tmp_path, make_state, capsys):
        t1, t2 = passing("T1"), failing("T2")
        log = self.apply_all(tmp_path, make_state, [t1, t2])
        assert t1.applied and not t2.applied
        assert log.count() == 1
        assert capsys.readouterr().out.splitlines() == [error_line("T2")]

    def test_path_7_passing_then_passing(self, tmp_path, make_state, capsys):
        t1, t2 = passing("T1"), passing("T2")
        log = self.apply_all(tmp_path, make_state, [t1, t2])
        assert t1.applied and t2.applied
        assert log.count() == 0
        assert capsys.readouterr().out == ""

    def test_path_8_loop_runs_many_times(self, tmp_path, make_state, capsys):
        transactions = [passing("T1"), failing("T2"), failing("T3"), passing("T4"), passing("T5")] # M = 5
        log = self.apply_all(tmp_path, make_state, transactions)
        assert [t.applied for t in transactions] == [True, False, False, True, True]
        assert log.count() == 2
        assert capsys.readouterr().out.splitlines() == [error_line("T2"), error_line("T3")]