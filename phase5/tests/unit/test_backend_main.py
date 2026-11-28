"""Unit tests for backend.py: main and the script entry point."""
import runpy
import sys
from pathlib import Path

import pytest

from backend import EXIT_BAD_ARGUMENTS, USAGE, main
from control.back_end import EXIT_OK

REPOSITORY = Path(__file__).resolve().parents[3]
SAMPLE_DATA = REPOSITORY / "phase4" / "sample_data"
BACKEND_PY = REPOSITORY / "phase4" / "src" / "backend.py"


def sample_argv(tmp_path):
    """Command-line arguments for one run on the sample data, writing into tmp_path."""
    return ["backend.py",
            str(SAMPLE_DATA / "current_users.txt"), str(SAMPLE_DATA / "available_games.txt"),
            str(SAMPLE_DATA / "game_collection.txt"), str(SAMPLE_DATA / "merged_daily_transactions.txt"),
            str(tmp_path / "new_users.txt"), str(tmp_path / "new_games.txt"),
            str(tmp_path / "new_collection.txt")]


class TestMain:
    """Statement coverage for backend.main."""

    def test_wrong_number_of_arguments_prints_usage_and_returns_2(self, capsys):
        assert main(["backend.py", "only_one_file.txt"]) == EXIT_BAD_ARGUMENTS
        assert capsys.readouterr().err == USAGE + "\n"

    def test_seven_file_names_run_the_batch(self, tmp_path, capsys):
        assert main(sample_argv(tmp_path)) == EXIT_OK
        assert (tmp_path / "new_users.txt").exists()


class TestScriptEntryPoint:
    """Covers the if __name__ == "__main__" line: running the file exits with main's status."""

    def test_running_the_file_exits_with_mains_status(self, monkeypatch, capsys):
        monkeypatch.setattr(sys, "argv", ["backend.py"])
        with pytest.raises(SystemExit) as exit_info:
            runpy.run_path(str(BACKEND_PY), run_name="__main__")
        assert exit_info.value.code == EXIT_BAD_ARGUMENTS