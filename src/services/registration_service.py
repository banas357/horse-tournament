from __future__ import annotations
from typing import TYPE_CHECKING, List

from src.common.exceptions import RegistrationError, ValidationError, InvalidStatusError, DuplicateError
from src.enums.tournament_status import TournamentStatus
from src.enums.request_status import RequestStatus

if TYPE_CHECKING:
    from src.models.tournament import Tournament
    from src.models.horse import Horse
    from src.models.person import Participant
    from src.models.request import Request


class RegistrationService:
    def __init__(self, tournament: Tournament) -> None:
        self.tournament: Tournament = tournament
        self.tournament.status = TournamentStatus.REGISTRATION

    def is_participant_registered(self, horse: Horse, participant: Participant) -> bool:
        """Проверить, зарегистрирован ли участник"""
        for request in self.tournament.requests:
            if request.horse == horse and request.participant == participant:
                return True
        return False

    def is_tournament_open(self) -> bool:
        """Проверить, открыта ли регистрация"""
        return self.tournament._status == TournamentStatus.REGISTRATION

    def add_request(self, request: Request) -> None:
        """Добавить заявку"""
        if not self.is_tournament_open():
            raise RegistrationError("Registration is closed")

        if self.is_participant_registered(request.horse, request.participant):
            raise DuplicateError(f"Participant {request.participant.name} already registered with horse {request.horse.nickname}")

        self.tournament.requests.append(request)
        print(f"Request added: {request.participant.name} with horse {request.horse.nickname}")

    def approve_request(self, request: Request) -> None:
        """Одобрить заявку"""
        if request not in self.tournament.requests:
            raise RegistrationError(f"Request for {request.participant.name} not found in tournament")

        if request.status != RequestStatus.PENDING:
            raise InvalidStatusError(f"Cannot approve request with status {request.status}")

        request.status = RequestStatus.APPROVED
        print(f"Request approved for {request.participant.name}")

    def reject_request(self, request: Request, reason: str = "") -> None:
        """Отклонить заявку"""
        if request not in self.tournament.requests:
            raise RegistrationError(f"Request for {request.participant.name} not found in tournament")

        if request.status != RequestStatus.PENDING:
            raise InvalidStatusError(f"Cannot reject request with status {request.status}")

        request.status = RequestStatus.REJECTED
        reason_str = f": {reason}" if reason else ""
        print(f"Request rejected for {request.participant.name}{reason_str}")

    def get_pending_requests(self) -> List[Request]:
        """Получить все заявки в статусе PENDING"""
        return [r for r in self.tournament.requests if r.status == RequestStatus.PENDING]

    def get_approved_requests(self) -> List[Request]:
        """Получить все одобренные заявки"""
        return [r for r in self.tournament.requests if r.status == RequestStatus.APPROVED]

    def has_approved_participants(self) -> bool:
        """Проверить, есть ли хотя бы одна одобренная заявка"""
        return len(self.get_approved_requests()) > 0