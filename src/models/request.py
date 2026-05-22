from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from src.models.horse import Horse
from src.models.person import Participant
from src.enums.request_status import RequestStatus

if TYPE_CHECKING:
    from src.models.tournament import Tournament


@dataclass
class Request:
    tournament: Tournament
    participant: Participant
    horse: Horse
    start_numb: int = 0
    registration_date: datetime = None
    status: RequestStatus = RequestStatus.PENDING

    def __post_init__(self):
        if self.registration_date is None:
            self.registration_date = datetime.now()