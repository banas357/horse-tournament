import sys
import os
from pathlib import Path

root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

import pytest
from datetime import date, datetime
from src.models.tournament import Tournament
from src.models.prize import Prize
from src.models.person import Participant, Judge
from src.models.horse import Horse
from src.models.request import Request
from src.models.track import Track
from src.models.race import Race
from src.enums.horse_breed import HorseBreed
from src.enums.participant_rank import ParticipantRank
from src.enums.judge_qualification import JudgeQualification
from src.enums.track_surface import TrackSurface
from src.enums.request_status import RequestStatus


@pytest.fixture
def sample_tournament():
    prize = Prize(total_amount=10000)
    tournament = Tournament(
        name="Test Tournament",
        start_time=date(2024, 5, 1),
        end_time=date(2024, 5, 5),
        prize=prize
    )
    return tournament


@pytest.fixture
def sample_participant():
    return Participant(
        name="John Doe",
        age=30,
        rating=1500.0,
        rank=ParticipantRank.PROFESSIONAL
    )


@pytest.fixture
def sample_horse():
    return Horse(
        numb=1,
        nickname="Thunder",
        age=5,
        breed=HorseBreed.THOROUGHBRED,
        owner_name="John Doe"
    )


@pytest.fixture
def sample_request(sample_tournament, sample_participant, sample_horse):
    return Request(
        tournament=sample_tournament,
        participant=sample_participant,
        horse=sample_horse
    )


@pytest.fixture
def sample_track():
    return Track(
        name="Main Track",
        length=1200,
        surface=TrackSurface.DIRT
    )


@pytest.fixture
def sample_judge():
    return Judge(
        name="Jane Smith",
        age=45,
        qualification=JudgeQualification.FIRST
    )