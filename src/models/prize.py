from dataclasses import dataclass
from src.common.exceptions import ValidationError


@dataclass
class Prize:
    """Призовой фонд турнира"""
    total_amount: float
    first_place: float = 0.0
    second_place: float = 0.0
    third_place: float = 0.0

    def __post_init__(self):
        """Распределяем стандартно: 50%, 30%, 20%"""
        if self.total_amount < 0:
            raise ValidationError(f"Invalid total_amount: {self.total_amount}. Must be >= 0")

        if self.first_place < 0 or self.second_place < 0 or self.third_place < 0:
            raise ValidationError("Prize amounts cannot be negative")

        if self.first_place == 0.0 and self.total_amount > 0:
            self.first_place = self.total_amount * 0.5
            self.second_place = self.total_amount * 0.3
            self.third_place = self.total_amount * 0.2

        total_allocated = self.first_place + self.second_place + self.third_place
        if total_allocated > self.total_amount * 1.01:
            raise ValidationError(
                f"Total allocated prizes ({total_allocated}) exceeds total amount ({self.total_amount})")

    def get_prize_for_place(self, place: int) -> float:
        """Получить приз за место"""
        if place == 1:
            return self.first_place
        elif place == 2:
            return self.second_place
        elif place == 3:
            return self.third_place
        return 0.0
