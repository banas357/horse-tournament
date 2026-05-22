import pytest
from datetime import date, datetime, time
from src.models.tournament import Tournament
from src.models.prize import Prize
from src.models.person import Person, Participant, Judge
from src.models.horse import Horse
from src.models.request import Request
from src.models.track import Track
from src.models.race import Race
from src.models.race_result import RaceResult
from src.models.ticket import Ticket
from src.enums.horse_breed import HorseBreed
from src.enums.participant_rank import ParticipantRank
from src.enums.judge_qualification import JudgeQualification
from src.enums.track_surface import TrackSurface
from src.enums.request_status import RequestStatus
from src.enums.tournament_status import TournamentStatus
from src.common.exceptions import ValidationError


class TestPerson:
    def test_create_valid_person(self):
        person = Person(name="John Doe", age=30)
        assert person.name == "John Doe"
        assert person.age == 30
        assert person.notifications == []

    def test_person_empty_name(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            Person(name="", age=30)

    def test_person_name_too_long(self):
        with pytest.raises(ValidationError, match="too long"):
            Person(name="A" * 101, age=30)

    def test_person_negative_age(self):
        with pytest.raises(ValidationError, match="Invalid age"):
            Person(name="John", age=-5)

    def test_person_age_too_high(self):
        with pytest.raises(ValidationError, match="Invalid age"):
            Person(name="John", age=151)

    def test_person_update(self):
        person = Person(name="John", age=30)
        person.update("Test notification")
        assert len(person.notifications) == 1
        assert person.notifications[0] == "Test notification"


class TestParticipant:
    def test_create_valid_participant(self):
        participant = Participant(
            name="John Doe",
            age=30,
            rating=1500.0,
            rank=ParticipantRank.PROFESSIONAL
        )
        assert participant.rating == 1500.0
        assert participant.rank == ParticipantRank.PROFESSIONAL

    def test_participant_negative_rating(self):
        with pytest.raises(ValidationError, match="Invalid rating"):
            Participant(name="John", age=30, rating=-100)


class TestJudge:
    def test_create_valid_judge(self):
        judge = Judge(
            name="Jane Smith",
            age=45,
            qualification=JudgeQualification.FIRST
        )
        assert judge.qualification == JudgeQualification.FIRST


class TestHorse:
    def test_create_valid_horse(self):
        horse = Horse(
            numb=1,
            nickname="Thunder",
            age=5,
            breed=HorseBreed.THOROUGHBRED,
            owner_name="John Doe"
        )
        assert horse.nickname == "Thunder"
        assert horse.age == 5

    def test_horse_empty_nickname(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            Horse(numb=1, nickname="", age=5, breed=HorseBreed.THOROUGHBRED, owner_name="Owner")

    def test_horse_age_too_high(self):
        with pytest.raises(ValidationError, match="Invalid horse age"):
            Horse(numb=1, nickname="Thunder", age=50, breed=HorseBreed.THOROUGHBRED, owner_name="Owner")


class TestTournament:
    def test_create_valid_tournament(self):
        prize = Prize(total_amount=10000)
        tournament = Tournament(
            name="Championship",
            start_time=date(2024, 5, 1),
            end_time=date(2024, 5, 5),
            prize=prize
        )
        assert tournament.name == "Championship"
        assert tournament.status == TournamentStatus.REGISTRATION

    def test_tournament_empty_name(self):
        prize = Prize(total_amount=10000)
        with pytest.raises(ValidationError, match="cannot be empty"):
            Tournament(name="", start_time=date(2024, 5, 1), end_time=date(2024, 5, 5), prize=prize)

    def test_tournament_dates_invalid(self):
        prize = Prize(total_amount=10000)
        with pytest.raises(ValidationError, match="cannot be after"):
            Tournament(
                name="Tournament",
                start_time=date(2024, 5, 10),
                end_time=date(2024, 5, 1),
                prize=prize
            )

    def test_add_race(self, sample_tournament, sample_track):
        race = Race(
            numb=1,
            track=sample_track,
            start_time=datetime(2024, 5, 1, 14, 0)
        )
        sample_tournament.add_race(race)
        assert len(sample_tournament.races) == 1
        assert sample_tournament.races[0] == race

    def test_add_duplicate_race(self, sample_tournament, sample_track):
        race = Race(
            numb=1,
            track=sample_track,
            start_time=datetime(2024, 5, 1, 14, 0)
        )
        sample_tournament.add_race(race)
        with pytest.raises(ValidationError, match="already exists"):
            sample_tournament.add_race(race)

    def test_get_next_race(self, sample_tournament, sample_track):
        race1 = Race(numb=1, track=sample_track, start_time=datetime(2024, 5, 1, 14, 0))
        race2 = Race(numb=2, track=sample_track, start_time=datetime(2024, 5, 1, 16, 0))
        sample_tournament.add_race(race1)
        sample_tournament.add_race(race2)

        next_race = sample_tournament.get_next_race()
        assert next_race == race1

        next_race = sample_tournament.get_next_race()
        assert next_race == race2

        next_race = sample_tournament.get_next_race()
        assert next_race is None


class TestTrack:
    def test_create_valid_track(self):
        track = Track(name="Main", length=1200, surface=TrackSurface.DIRT)
        assert track.name == "Main"
        assert track.length == 1200
        assert track.readiness_status is False

    def test_track_invalid_length(self):
        with pytest.raises(ValidationError, match="Invalid track length"):
            Track(name="Track", length=0)

    def test_track_length_too_long(self):
        with pytest.raises(ValidationError, match="too long"):
            Track(name="Track", length=15000)

    def test_track_prepare(self):
        track = Track(name="Main", length=1200)
        assert track.readiness_status is False
        track.prepare()
        assert track.readiness_status is True


class TestPrize:
    def test_create_prize_with_auto_distribution(self):
        prize = Prize(total_amount=10000)
        assert prize.total_amount == 10000
        assert prize.first_place == 5000
        assert prize.second_place == 3000
        assert prize.third_place == 2000

    def test_create_prize_with_custom_distribution(self):
        prize = Prize(total_amount=10000, first_place=6000, second_place=2500, third_place=1500)
        assert prize.first_place == 6000
        assert prize.second_place == 2500
        assert prize.third_place == 1500

    def test_prize_distribution_exceeds_total(self):
        with pytest.raises(ValidationError, match="exceeds total amount"):
            Prize(total_amount=10000, first_place=6000, second_place=3000, third_place=2000)

    def test_get_prize_for_place(self):
        prize = Prize(total_amount=10000)
        assert prize.get_prize_for_place(1) == 5000
        assert prize.get_prize_for_place(2) == 3000
        assert prize.get_prize_for_place(3) == 2000
        assert prize.get_prize_for_place(4) == 0.0


class TestRace:
    def test_create_valid_race(self, sample_track):
        race = Race(
            numb=1,
            track=sample_track,
            start_time=datetime(2024, 5, 1, 14, 0)
        )
        assert race.numb == 1
        assert race.track == sample_track
        assert race.requests == []

    def test_race_without_track(self):
        with pytest.raises(ValidationError, match="must have a track"):
            Race(numb=1, track=None, start_time=datetime.now())

    def test_race_invalid_number(self, sample_track):
        with pytest.raises(ValidationError, match="Invalid race number"):
            Race(numb=0, track=sample_track, start_time=datetime.now())

    def test_race_hash(self, sample_track):
        race1 = Race(numb=1, track=sample_track, start_time=datetime(2024, 5, 1, 14, 0))
        race2 = Race(numb=1, track=sample_track, start_time=datetime(2024, 5, 1, 14, 0))
        assert hash(race1) == hash(race2)


class TestRaceResult:
    def test_create_valid_result(self, sample_track, sample_request):
        race = Race(numb=1, track=sample_track, start_time=datetime.now())
        result = RaceResult(
            race=race,
            request=sample_request,
            finish_time=time(0, 2, 30),
            place=1,
            points=25
        )
        assert result.place == 1
        assert result.points == 25

    def test_result_invalid_place(self, sample_track, sample_request):
        race = Race(numb=1, track=sample_track, start_time=datetime.now())
        with pytest.raises(ValidationError, match="Invalid place"):
            RaceResult(race=race, request=sample_request, finish_time=time(0, 2, 30), place=0, points=25)

    def test_result_negative_points(self, sample_track, sample_request):
        race = Race(numb=1, track=sample_track, start_time=datetime.now())
        with pytest.raises(ValidationError, match="Points cannot be negative"):
            RaceResult(race=race, request=sample_request, finish_time=time(0, 2, 30), place=1, points=-5)


class TestTicket:
    def test_create_valid_ticket(self):
        ticket = Ticket(ticket_id=1, price=50.0, place=10, row=2)
        assert ticket.ticket_id == 1
        assert ticket.price == 50.0
        assert ticket.is_sold is False
        assert ticket.owner_name is None

    def test_ticket_negative_price(self):
        with pytest.raises(ValidationError, match="Invalid price"):
            Ticket(ticket_id=1, price=-10.0, place=10)