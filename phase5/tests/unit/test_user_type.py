"""Statement coverage unit tests for UserType."""

import pytest

from state.user_type import UserType


class TestCode:
    """Tests retrieving account type codes."""

    @pytest.mark.parametrize("user_type, expected", [
        (UserType.ADMIN, "AA"),
        (UserType.FULL_STANDARD, "FS"),
        (UserType.BUY_STANDARD, "BS"),
        (UserType.SELL_STANDARD, "SS"),
        (UserType.ACCOUNT_MANAGER, "AM"),
    ])
    def test_code_returns_account_type(self, user_type, expected):
        assert user_type.code == expected


class TestFromCode:
    """Tests converting account codes into UserType values."""

    @pytest.mark.parametrize("code, expected", [
        ("AA", UserType.ADMIN),
        ("FS", UserType.FULL_STANDARD),
        ("BS", UserType.BUY_STANDARD),
        ("SS", UserType.SELL_STANDARD),
        ("AM", UserType.ACCOUNT_MANAGER),
    ])
    def test_from_code_valid(self, code, expected):
        assert UserType.from_code(code) == expected

    @pytest.mark.parametrize("code", [
        "XX",
        "",
        "aa",
    ], ids=["unknown", "empty", "lowercase"])
    def test_from_code_invalid(self, code):
        with pytest.raises(ValueError, match="unknown account type code"):
            UserType.from_code(code)