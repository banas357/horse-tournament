from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional, TYPE_CHECKING

from src.enums.tournament_status import TournamentStatus
from src.models.prize import Prize
from src.models.track import Track
from src.common.exceptions import ValidationError

if TYPE_CHECKING:
    from src.models.request import Request
    from src.models.race import Race
    from src.models.person import Judge


@dataclass
class Tournament:
    name: str
    start_time: date
    end_time: date
    prize: Prize
    tracks: List[Track] = field(default_factory=list)
    _status: TournamentStatus = TournamentStatus.REGISTRATION
    requests: List[Request] = field(default_factory=list)
    races: List[Race] = field(default_factory=list)
    judges: List[Judge] = field(default_factory=list)

    def __post_init__(self):
        """Валидация данных турнира"""
        if not self.name or not self.name.strip():
            raise ValidationError("Tournament name cannot be empty")

        if len(self.name) > 100:
            raise ValidationError("Tournament name too long (max 100 characters)")

        if self.start_time > self.end_time:
            raise ValidationError(f"Start date {self.start_time} cannot be after end date {self.end_time}")

    def add_race(self, race: Race) -> None:
        """Добавить забег"""
        if race in self.races:
            raise ValidationError(f"Race {race.numb} already exists in tournament")

        self.races.append(race)

    def get_next_race(self) -> Optional[Race]:
        """Получить следующий забег"""
        if self.races:
            return self.races.pop(0)
        return None

    @property
    def status(self) -> TournamentStatus:
        return self._status

    @status.setter
    def status(self, new_status: TournamentStatus) -> None:
        self._status = new_status