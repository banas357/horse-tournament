from __future__ import annotations
import random
from typing import List, TYPE_CHECKING

from src.enums.tournament_status import TournamentStatus
from src.enums.request_status import RequestStatus
from src.common.exceptions import ValidationError, InvalidStatusError

if TYPE_CHECKING:
    from src.models.race import Race
    from src.models.tournament import Tournament
    from src.models.track import Track


class PreparationService:
    def __init__(self, tournament: Tournament) -> None:
        self.tournament: Tournament = tournament

    def prepare_track(self, track: Track) -> None:
        """Подготовить трассу"""
        if track.readiness_status:
            print(f"Track '{track.name}' is already prepared")
            return
        
        track.prepare()
        print(f"Track '{track.name}' prepared for competition")

    def add_race(self, race: Race) -> None:
        """Добавить новый забег"""
        if not race.track.readiness_status:
            raise ValidationError(f"Cannot add race: track '{race.track.name}' is not prepared")

        self.tournament.add_race(race)
        print(f"Race {race.numb} added to tournament")

    def drawing(self) -> None:
        """Жеребьевка"""
        requests = self.tournament.requests
        if not requests:
            print("No participants registered")
            return

        if self.tournament.status != TournamentStatus.REGISTRATION:
            raise InvalidStatusError(
                f"Cannot perform drawing when tournament status is {self.tournament.status}. "
                "Drawing must be done before preparation."
            )

        numbers = list(range(1, len(requests) + 1))
        random.shuffle(numbers)

        for request, numb in zip(requests, numbers):
            request.start_numb = numb

        print("Drawing completed!")
        for req in requests:
            print(f"  {req.participant.name} on {req.horse.nickname} - Start number: {req.start_numb}")

    def create_races(self, participants_per_race: int = 10) -> List[Race]:
        """Создать забеги из зарегистрированных участников"""
        from src.models.race import Race

        if participants_per_race <= 0:
            raise ValidationError(f"Invalid participants_per_race: {participants_per_race}. Must be > 0")

        if participants_per_race > 20:
            raise ValidationError(f"Too many participants per race: {participants_per_race}. Max 20")

        approved_requests = [r for r in self.tournament.requests if r.status == RequestStatus.APPROVED]

        if not approved_requests:
            print("No approved participants to create races")
            return []

        sorted_requests = sorted(approved_requests, key=lambda r: r.start_numb)

        races = []
        for i in range(0, len(sorted_requests), participants_per_race):
            race_requests = sorted_requests[i:i + participants_per_race]
            if race_requests:
                race = Race(
                    numb=len(races) + 1,
                    track=self.tournament.tracks[0] if self.tournament.tracks else None,
                    start_time=None,
                    requests=race_requests
                )
                self.add_race(race)
                races.append(race)

        return races