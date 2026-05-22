from dataclasses import dataclass
from datetime import time
from typing import Optional
from src.models.race import Race
from src.models.request import Request
from src.common.exceptions import ValidationError


@dataclass
class RaceResult:
    race: Race
    request: Request
    finish_time: time
    place: int
    points: int

    def __post_init__(self):
        """Валидация данных результата забега"""
        if not self.race:
            raise ValidationError("RaceResult must have a race")

        if not self.request:
            raise ValidationError("RaceResult must have a request")

        if self.place < 1:
            raise ValidationError(f"Invalid place: {self.place}. Must be >= 1")

        if self.points < 0:
            raise ValidationError(f"Invalid points: {self.points}. Points cannot be negative")