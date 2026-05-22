from dataclasses import dataclass
from src.enums.horse_breed import HorseBreed
from src.common.exceptions import ValidationError


@dataclass
class Horse:
    numb: int
    nickname: str
    age: int
    breed: HorseBreed
    owner_name: str

    def __post_init__(self):
        """Валидация данных лошади"""
        if not self.nickname or not self.nickname.strip():
            raise ValidationError("Horse nickname cannot be empty")

        if len(self.nickname) > 50:
            raise ValidationError("Horse nickname too long (max 50 characters)")

        if self.age < 0:
            raise ValidationError(f"Invalid horse age: {self.age}. Age must be >= 0")

        if self.age > 40:
            raise ValidationError(f"Invalid horse age: {self.age}. Age must be <= 40")

        if not self.owner_name or not self.owner_name.strip():
            raise ValidationError("Owner name cannot be empty")

        if self.numb < 0:
            raise ValidationError(f"Invalid horse number: {self.numb}")