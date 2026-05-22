from __future__ import annotations
import random
from datetime import time
from typing import List, TYPE_CHECKING

from src.enums.tournament_status import TournamentStatus
from src.services.announcer_service import CompetitionAnnouncer
from src.common.exceptions import ValidationError

if TYPE_CHECKING:
    from src.models.tournament import Tournament
    from src.models.race import Race
    from src.models.race_result import RaceResult


class CompetitionService:
    def __init__(self, tournament: Tournament) -> None:
        self.tournament = tournament
        self.announcer = CompetitionAnnouncer()
        self.results: List[RaceResult] = []

    def start_race(self, race: Race) -> None:
        """Начать забег"""
        if not race.requests:
            raise ValidationError(f"Cannot start race {race.numb}: no participants")

        self.announcer.notify_participants(
            f"Race {race.numb} is about to begin on track {race.track.name}",
            "start_of_race"
        )
        print(f"Race {race.numb} started at {race.start_time}")
        self._simulate_race(race)

    def _simulate_race(self, race: Race) -> None:
        """Симуляция забега"""
        from src.models.race_result import RaceResult

        participants = race.requests
        random.shuffle(participants)

        points = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]

        for i, request in enumerate(participants[:10]):
            result = RaceResult(
                race=race,
                request=request,
                finish_time=time(0, random.randint(1, 3), random.randint(0, 59)),
                place=i + 1,
                points=points[i] if i < len(points) else 0
            )
            self.results.append(result)
            print(f"  {result.place} place: {request.participant.name} on {request.horse.nickname} - {result.points} points")

    def finish_race(self, race: Race) -> None:
        """Завершить забег"""
        self.announcer.notify_participants(
            f"Race {race.numb} has finished!",
            "race_finished"
        )
        print(f"Race {race.numb} finished")

    def get_results_by_race(self, race: Race) -> List[RaceResult]:
        """Получить результаты забега"""
        return [r for r in self.results if r.race == race]