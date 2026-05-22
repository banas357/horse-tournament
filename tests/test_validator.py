import pytest
from datetime import date, datetime
from src.common.validator import Validator, InputValidator
from src.common.exceptions import ValidationError
from unittest.mock import patch


class TestValidator:
    def test_validate_not_empty(self):
        assert Validator.validate_not_empty("hello", "field") == "hello"
        assert Validator.validate_not_empty("  trimmed  ", "field") == "trimmed"

        with pytest.raises(ValidationError, match="cannot be empty"):
            Validator.validate_not_empty("", "field")

        with pytest.raises(ValidationError, match="cannot be empty"):
            Validator.validate_not_empty("   ", "field")

    def test_validate_length(self):
        assert Validator.validate_length("test", "field", min_len=1, max_len=10) == "test"

        with pytest.raises(ValidationError, match="cannot be empty"):
            Validator.validate_length("", "field", min_len=5)

        with pytest.raises(ValidationError, match="must be at least"):
            Validator.validate_length("ab", "field", min_len=5)

        with pytest.raises(ValidationError, match="must be at most"):
            Validator.validate_length("this is too long", "field", max_len=5)

    def test_validate_int(self):
        assert Validator.validate_int("10", "field") == 10
        assert Validator.validate_int(20, "field") == 20

        with pytest.raises(ValidationError, match="must be an integer"):
            Validator.validate_int("not a number", "field")

        with pytest.raises(ValidationError, match="must be >= 5"):
            Validator.validate_int(3, "field", min_val=5)

        with pytest.raises(ValidationError, match="must be <= 10"):
            Validator.validate_int(15, "field", max_val=10)

    def test_validate_float(self):
        assert Validator.validate_float("10.5", "field") == 10.5
        assert Validator.validate_float(20.0, "field") == 20.0

        with pytest.raises(ValidationError, match="must be a number"):
            Validator.validate_float("not a number", "field")

    def test_validate_date(self):
        assert Validator.validate_date("2024-05-01", "field") == date(2024, 5, 1)

        with pytest.raises(ValidationError, match="YYYY-MM-DD"):
            Validator.validate_date("05/01/2024", "field")

    def test_validate_datetime(self):
        assert Validator.validate_datetime("2024-05-01T14:30:00", "field") == datetime(2024, 5, 1, 14, 30)

        with pytest.raises(ValidationError, match="YYYY-MM-DDTHH:MM:SS"):
            Validator.validate_datetime("invalid", "field")

    def test_validate_choice(self):
        choices = ["red", "green", "blue"]
        assert Validator.validate_choice("green", choices, "color") == "green"

        with pytest.raises(ValidationError, match="must be one of"):
            Validator.validate_choice("yellow", choices, "color")

    def test_validate_positive(self):
        assert Validator.validate_positive(10, "field") == 10
        assert Validator.validate_positive(0, "field") == 0

        with pytest.raises(ValidationError, match="must be >= 0"):
            Validator.validate_positive(-5, "field")

    def test_validate_age(self):
        assert Validator.validate_age(30, "age") == 30

        with pytest.raises(ValidationError, match="must be >= 0"):
            Validator.validate_age(-5, "age")

        with pytest.raises(ValidationError, match="must be <= 150"):
            Validator.validate_age(200, "age")

    def test_validate_rating(self):
        assert Validator.validate_rating(1500) == 1500

        with pytest.raises(ValidationError, match="must be >= 0"):
            Validator.validate_rating(-100)

        with pytest.raises(ValidationError, match="must be <= 3000"):
            Validator.validate_rating(3500)

    def test_validate_horse_age(self):
        assert Validator.validate_horse_age(5) == 5

        with pytest.raises(ValidationError, match="must be <= 40"):
            Validator.validate_horse_age(50)

    def test_validate_track_length(self):
        assert Validator.validate_track_length(1200) == 1200

        with pytest.raises(ValidationError, match="must be >= 100"):
            Validator.validate_track_length(50)

        with pytest.raises(ValidationError, match="must be <= 10000"):
            Validator.validate_track_length(15000)


class TestInputValidator:
    def test_get_int_valid(self):
        validator = InputValidator()
        with patch('builtins.input', return_value="10"):
            result = validator.get_int("Enter number: ", "Number")
            assert result == 10

    def test_get_int_invalid_then_valid(self):
        validator = InputValidator()
        with patch('builtins.input', side_effect=["abc", "15"]):
            result = validator.get_int("Enter number: ", "Number")
            assert result == 15

    def test_get_float_valid(self):
        validator = InputValidator()
        with patch('builtins.input', return_value="10.5"):
            result = validator.get_float("Enter number: ", "Number")
            assert result == 10.5

    def test_get_string_valid(self):
        validator = InputValidator()
        with patch('builtins.input', return_value="Hello World"):
            result = validator.get_string("Enter text: ", "Text")
            assert result == "Hello World"

    def test_get_date_valid(self):
        validator = InputValidator()
        with patch('builtins.input', return_value="2024-05-01"):
            result = validator.get_date("Enter date: ", "Date")
            assert result == date(2024, 5, 1)

    def test_get_choice_by_number(self):
        validator = InputValidator()
        choices = ["Option1", "Option2", "Option3"]
        with patch('builtins.input', return_value="2"):
            result = validator.get_choice_by_number("Choose: ", choices, "Option")
            assert result == "Option2"

    def test_get_choice_by_number_invalid(self):
        validator = InputValidator()
        choices = ["Option1", "Option2", "Option3"]
        with patch('builtins.input', side_effect=["5", "2"]):
            result = validator.get_choice_by_number("Choose: ", choices, "Option")
            assert result == "Option2"

    def test_get_choice_by_name(self):
        validator = InputValidator()
        choices = ["Red", "Green", "Blue"]
        with patch('builtins.input', return_value="green"):
            result = validator.get_choice_by_name("Choose: ", choices, "Color")
            assert result == "Green"

    def test_get_optional_int_with_default(self):
        validator = InputValidator()
        with patch('builtins.input', return_value=""):
            result = validator.get_optional_int("Enter: ", default=5, field_name="Number")
            assert result == 5

    def test_get_yes_no_yes(self):
        validator = InputValidator()
        with patch('builtins.input', return_value="y"):
            result = validator.get_yes_no("Confirm? ")
            assert result is True

    def test_get_yes_no_no(self):
        validator = InputValidator()
        with patch('builtins.input', return_value="n"):
            result = validator.get_yes_no("Confirm? ")
            assert result is False

    def test_get_yes_no_default(self):
        validator = InputValidator()
        with patch('builtins.input', return_value=""):
            result = validator.get_yes_no("Confirm? ", default=True)
            assert result is True