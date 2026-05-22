from datetime import date, datetime
from typing import Any, Optional
from src.common.exceptions import ValidationError


class Validator:
    """Класс для валидации различных типов данных"""

    @staticmethod
    def validate_not_empty(value: str, field_name: str) -> str:
        """Проверяет, что строка не пустая"""
        if not value or not value.strip():
            raise ValidationError(f"{field_name} cannot be empty")
        return value.strip()

    @staticmethod
    def validate_length(value: str, field_name: str, min_len: int = 1, max_len: int = 100) -> str:
        """Проверяет длину строки"""
        value = Validator.validate_not_empty(value, field_name)
        if len(value) < min_len:
            raise ValidationError(f"{field_name} must be at least {min_len} characters")
        if len(value) > max_len:
            raise ValidationError(f"{field_name} must be at most {max_len} characters")
        return value

    @staticmethod
    def validate_int(value: Any, field_name: str, min_val: Optional[int] = None,
                     max_val: Optional[int] = None) -> int:
        """Проверяет целое число"""
        try:
            int_val = int(value)
        except (ValueError, TypeError):
            raise ValidationError(f"{field_name} must be an integer")

        if min_val is not None and int_val < min_val:
            raise ValidationError(f"{field_name} must be >= {min_val}")
        if max_val is not None and int_val > max_val:
            raise ValidationError(f"{field_name} must be <= {max_val}")
        return int_val

    @staticmethod
    def validate_float(value: Any, field_name: str, min_val: Optional[float] = None,
                       max_val: Optional[float] = None) -> float:
        """Проверяет число с плавающей точкой"""
        try:
            float_val = float(value)
        except (ValueError, TypeError):
            raise ValidationError(f"{field_name} must be a number")

        if min_val is not None and float_val < min_val:
            raise ValidationError(f"{field_name} must be >= {min_val}")
        if max_val is not None and float_val > max_val:
            raise ValidationError(f"{field_name} must be <= {max_val}")
        return float_val

    @staticmethod
    def validate_date(value: str, field_name: str) -> date:
        """Проверяет дату в формате YYYY-MM-DD"""
        try:
            return date.fromisoformat(value)
        except ValueError:
            raise ValidationError(f"{field_name} must be in YYYY-MM-DD format")

    @staticmethod
    def validate_datetime(value: str, field_name: str) -> datetime:
        """Проверяет дату и время"""
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            raise ValidationError(f"{field_name} must be in YYYY-MM-DDTHH:MM:SS format")

    @staticmethod
    def validate_choice(value: Any, choices: list, field_name: str) -> Any:
        """Проверяет, что значение есть в списке допустимых"""
        if value not in choices:
            choices_str = ", ".join(str(c) for c in choices)
            raise ValidationError(f"{field_name} must be one of: {choices_str}")
        return value

    @staticmethod
    def validate_positive(value: float, field_name: str) -> float:
        """Проверяет, что число положительное"""
        return Validator.validate_float(value, field_name, min_val=0)

    @staticmethod
    def validate_age(value: int, field_name: str, min_age: int = 0, max_age: int = 150) -> int:
        """Проверяет возраст"""
        return Validator.validate_int(value, field_name, min_val=min_age, max_val=max_age)

    @staticmethod
    def validate_rating(value: float) -> float:
        """Проверяет рейтинг участника (0-3000)"""
        return Validator.validate_float(value, "Rating", min_val=0, max_val=3000)

    @staticmethod
    def validate_dates(start_date: date, end_date: date) -> None:
        """Проверяет, что дата начала не позже даты окончания"""
        if start_date > end_date:
            raise ValidationError("Start date cannot be after end date")

    @staticmethod
    def validate_horse_age(age: int) -> int:
        """Проверяет возраст лошади (0-40)"""
        return Validator.validate_int(age, "Horse age", min_val=0, max_val=40)

    @staticmethod
    def validate_track_length(length: int) -> int:
        """Проверяет длину трассы (100-10000 метров)"""
        return Validator.validate_int(length, "Track length", min_val=100, max_val=10000)


class InputValidator:
    """Класс для безопасного ввода данных с консоли"""

    def __init__(self):
        self.validator = Validator()

    def get_int(self, prompt: str, field_name: str = "Value",
                min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
        """Безопасный ввод целого числа"""
        while True:
            try:
                value = input(prompt).strip()
                if not value:
                    print(f"  {field_name} cannot be empty")
                    continue
                return self.validator.validate_int(value, field_name, min_val, max_val)
            except ValidationError as e:
                print(f"  {e}")

    def get_float(self, prompt: str, field_name: str = "Value",
                  min_val: Optional[float] = None, max_val: Optional[float] = None) -> float:
        """Безопасный ввод числа с плавающей точкой"""
        while True:
            try:
                value = input(prompt).strip()
                if not value:
                    print(f"  {field_name} cannot be empty")
                    continue
                return self.validator.validate_float(value, field_name, min_val, max_val)
            except ValidationError as e:
                print(f"  {e}")

    def get_string(self, prompt: str, field_name: str = "Value",
                   min_len: int = 1, max_len: int = 100, allow_empty: bool = False) -> str:
        """Безопасный ввод строки"""
        while True:
            value = input(prompt).strip()
            if not value and allow_empty:
                return ""
            if not value:
                print(f"  {field_name} cannot be empty")
                continue
            try:
                return self.validator.validate_length(value, field_name, min_len, max_len)
            except ValidationError as e:
                print(f"  {e}")

    def get_date(self, prompt: str, field_name: str = "Date") -> date:
        """Безопасный ввод даты"""
        while True:
            try:
                value = input(prompt).strip()
                if not value:
                    print(f"  {field_name} cannot be empty")
                    continue
                return self.validator.validate_date(value, field_name)
            except ValidationError as e:
                print(f"  {e}")

    def get_choice_by_number(self, prompt: str, choices: list, field_name: str = "Choice") -> Any:
        """Выбор из списка по номеру (1, 2, 3...)

        Args:
            prompt: Приглашение для ввода
            choices: Список допустимых значений
            field_name: Название поля для сообщений об ошибках
        """
        # Показываем варианты выбора с номерами
        print(f"  Available {field_name.lower()}s:")
        for i, choice in enumerate(choices, 1):
            # Получаем отображаемое значение (value если это Enum, иначе str)
            display_value = choice.value if hasattr(choice, 'value') else str(choice)
            print(f"    {i}. {display_value}")

        while True:
            try:
                value = input(prompt).strip()
                if not value:
                    print(f"  {field_name} cannot be empty")
                    continue

                int_val = int(value)
                if 1 <= int_val <= len(choices):
                    return choices[int_val - 1]
                else:
                    print(f"  Please enter a number between 1 and {len(choices)}")
            except ValueError:
                print(f"  Invalid input. Please enter a number (1-{len(choices)})")

    def get_choice_by_name(self, prompt: str, choices: list, field_name: str = "Choice") -> Any:
        """Выбор из списка по названию"""
        valid_names = []
        choice_map = {}

        for choice in choices:
            if hasattr(choice, 'value'):
                name_lower = choice.value.lower()
                choice_map[name_lower] = choice
                valid_names.append(choice.value)
            else:
                name_lower = str(choice).lower()
                choice_map[name_lower] = choice
                valid_names.append(str(choice))

        while True:
            try:
                value = input(prompt).strip().lower()
                if not value:
                    print(f"  {field_name} cannot be empty")
                    continue

                if value in choice_map:
                    return choice_map[value]
                else:
                    print(f"  Invalid choice. Please choose from: {', '.join(valid_names)}")
            except ValidationError as e:
                print(f"  {e}")

    def get_optional_int(self, prompt: str, default: int, field_name: str = "Value",
                         min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
        """Ввод целого числа с значением по умолчанию"""
        value = input(prompt).strip()
        if not value:
            return default
        try:
            return self.validator.validate_int(value, field_name, min_val, max_val)
        except ValidationError as e:
            print(f"  {e}. Using default: {default}")
            return default

    def get_yes_no(self, prompt: str, default: Optional[bool] = None) -> bool:
        """Ввод да/нет"""
        while True:
            value = input(prompt).strip().lower()
            if not value and default is not None:
                return default
            if value in ('y', 'yes', 'да'):
                return True
            if value in ('n', 'no', 'нет'):
                return False
            print("  Please enter 'y' or 'n'")