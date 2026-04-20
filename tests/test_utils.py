"""
Unit tests for libraries.utils module.
"""
from unittest.mock import Mock, patch

from libraries.utils import get_number_or_quit, get_user_dates


class TestGetNumberOrQuit:
    """Test cases for get_number_or_quit function."""

    def test_get_number_or_quit_with_valid_input(self):
        bot_instance = Mock()
        bot_instance.numbers = []

        with patch("builtins.input", side_effect=["2", "3", "q"]):
            with patch("builtins.print"):
                result = get_number_or_quit(bot_instance)

        assert result == [2, 3]
        assert bot_instance.numbers == [2, 3]

    def test_get_number_or_quit_with_invalid_input(self):
        """Test getting numbers with invalid input."""
        bot_instance = Mock()
        bot_instance.numbers = []

        with patch("builtins.input", side_effect=["invalid", "3", "q"]):
            with patch("builtins.print"):
                result = get_number_or_quit(bot_instance)

        assert result == [3]
        assert bot_instance.numbers == [3]

    def test_get_number_or_quit_with_one_in_list(self):
        """Test that if 1 is in the list, all other numbers are removed."""
        bot_instance = Mock()
        bot_instance.numbers = []

        with patch("builtins.input", side_effect=["1", "2", "3", "q"]):
            with patch("builtins.print"):
                result = get_number_or_quit(bot_instance)

        assert result == [1]
        assert bot_instance.numbers == [1]

    def test_get_number_or_quit_immediate_quit(self):
        """Test quitting immediately."""
        bot_instance = Mock()
        bot_instance.numbers = []

        with patch("builtins.input", return_value="q"):
            with patch("builtins.print"):
                result = get_number_or_quit(bot_instance)

        assert result == []
        assert bot_instance.numbers == []


class TestGetUserDates:
    """Test cases for get_user_dates function."""

    def test_get_user_dates_valid_input(self):
        """Test getting dates with valid input."""
        bot_instance = Mock()

        with patch("builtins.input", side_effect=["01/01/2024", "01/31/2024"]):
            start_date, end_date = get_user_dates(bot_instance)

        assert start_date == "01/01/2024"
        assert end_date == "01/31/2024"

    def test_get_user_dates_invalid_format(self):
        """Test getting dates with invalid format."""
        bot_instance = Mock()

        with patch("builtins.input", side_effect=["invalid", "01/01/2024", "01/31/2024"]):
            with patch("builtins.print"):
                start_date, end_date = get_user_dates(bot_instance)

        assert start_date == "01/01/2024"
        assert end_date == "01/31/2024"

    def test_get_user_dates_end_before_start(self):
        """Test getting dates where end date is before start date."""
        bot_instance = Mock()

        with patch(
            "builtins.input", side_effect=["01/31/2024", "01/01/2024", "01/01/2024", "01/31/2024"]
        ):
            with patch("builtins.print"):
                start_date, end_date = get_user_dates(bot_instance)

        assert start_date == "01/01/2024"
        assert end_date == "01/31/2024"

    def test_get_user_dates_returns_tuple(self):
        """Test that get_user_dates returns a tuple."""
        bot_instance = Mock()

        with patch("builtins.input", side_effect=["01/01/2024", "01/31/2024"]):
            result = get_user_dates(bot_instance)

        assert isinstance(result, tuple)
        assert len(result) == 2
