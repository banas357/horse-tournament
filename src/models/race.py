from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, TYPE_CHECKING

from src.models.track import Track
from src.common.exceptions import ValidationError

if TYPE_CHECKING:
    from src.models.request import Request


@dataclass
class Race:
    track: Track
    start_time: datetime
    numb: int
    requests: List[Request] = field(default_factory=list)

    def __post_init__(self):
        """Валидация данных забега"""
        if not self.track:
            raise ValidationError("Race must have a track")

        if self.numb < 1:
            raise ValidationError(f"Invalid race number: {self.numb}. Must be >= 1")

    def __hash__(self) -> int:
        return hash((self.numb, self.start_time))

    def __eq__(self, other) -> bool:
        if not isinstance(other, Race):
            return False
        return self.numb == other.numb and self.start_time == other.start_time