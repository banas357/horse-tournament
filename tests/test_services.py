import pytest
from datetime import date, datetime
from unittest.mock import Mock, patch
from src.services.registration_service import RegistrationService
from src.services.preparation_service import PreparationService
from src.services.competition_service import CompetitionService
from src.services.judging_service import JudgingService
from src.services.ticket_service import TicketService
from src.services.announcer_service import Announcer, CompetitionAnnouncer
from src.enums.tournament_status import TournamentStatus
from src.enums.request_status import RequestStatus
from src.common.exceptions import RegistrationError, ValidationError, InvalidStatusError, DuplicateError, NotFoundError


class TestAnnouncer:
    def test_subscribe_and_notify(self):
        announcer = Announcer()
        mock_listener = Mock()
        mock_listener.update = Mock()

        announcer.subscribe("test_event", mock_listener)
        announcer.notify("test_event", "test_data")

        mock_listener.update.assert_called_once_with("test_data")

    def test_subscribe_duplicate(self):
        announcer = Announcer()
        mock_listener = Mock()

        announcer.subscribe("event", mock_listener)
        announcer.subscribe("event", mock_listener)

        assert len(announcer.listeners["event"]) == 1

    def test_unsubscribe(self):
        announcer = Announcer()
        mock_listener = Mock()

        announcer.subscribe("event", mock_listener)
        assert len(announcer.listeners["event"]) == 1

        announcer.unsubscribe("event", mock_listener)
        assert len(announcer.listeners["event"]) == 0

    def test_notify_no_listeners(self):
        announcer = Announcer()
        announcer.notify("nonexistent_event", "data")


class TestCompetitionAnnouncer:
    def test_subscribe_participant(self, sample_participant):
        announcer = CompetitionAnnouncer()
        announcer.subscribe_participant("start_of_race", sample_participant)

        assert "start_of_race" in announcer.participants
        assert sample_participant in announcer.participants["start_of_race"]
        assert "start_of_race" in announcer.listeners
        assert sample_participant in announcer.listeners["start_of_race"]

    def test_notify_participants(self, sample_participant):
        announcer = CompetitionAnnouncer()
        announcer.subscribe_participant("start_of_race", sample_participant)

        announcer.notify_participants("Race starting!", "start_of_race")

        assert len(sample_participant.notifications) == 1
        assert sample_participant.notifications[0] == "Race starting!"


class TestRegistrationService:
    def test_initial_status(self, sample_tournament):
        service = RegistrationService(sample_tournament)
        assert service.tournament.status == TournamentStatus.REGISTRATION

    def test_add_request(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.add_request(sample_request)
        assert len(sample_tournament.requests) == 1
        assert sample_request.status == RequestStatus.PENDING

    def test_add_duplicate_request(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.add_request(sample_request)

        with pytest.raises(DuplicateError, match="already registered"):
            service.add_request(sample_request)

    def test_add_request_when_closed(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.tournament.status = TournamentStatus.PREPARATION

        with pytest.raises(RegistrationError, match="Registration is closed"):
            service.add_request(sample_request)

    def test_approve_request(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.add_request(sample_request)
        service.approve_request(sample_request)

        assert sample_request.status == RequestStatus.APPROVED

    def test_approve_nonexistent_request(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)

        with pytest.raises(RegistrationError, match="not found"):
            service.approve_request(sample_request)

    def test_approve_already_approved(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.add_request(sample_request)
        service.approve_request(sample_request)

        with pytest.raises(InvalidStatusError):
            service.approve_request(sample_request)

    def test_reject_request(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.add_request(sample_request)
        service.reject_request(sample_request, "Too young")

        assert sample_request.status == RequestStatus.REJECTED

    def test_get_pending_requests(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.add_request(sample_request)

        pending = service.get_pending_requests()
        assert len(pending) == 1

        service.approve_request(sample_request)
        pending = service.get_pending_requests()
        assert len(pending) == 0

    def test_get_approved_requests(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        service.add_request(sample_request)

        approved = service.get_approved_requests()
        assert len(approved) == 0

        service.approve_request(sample_request)
        approved = service.get_approved_requests()
        assert len(approved) == 1

    def test_has_approved_participants(self, sample_tournament, sample_request):
        service = RegistrationService(sample_tournament)
        assert service.has_approved_participants() is False

        service.add_request(sample_request)
        assert service.has_approved_participants() is False

        service.approve_request(sample_request)
        assert service.has_approved_participants() is True


class TestPreparationService:
    def test_prepare_track(self, sample_track):
        service = PreparationService(Mock())
        assert sample_track.readiness_status is False

        service.prepare_track(sample_track)
        assert sample_track.readiness_status is True

    def test_prepare_already_prepared_track(self, sample_track, capsys):
        service = PreparationService(Mock())
        sample_track.prepare()
        service.prepare_track(sample_track)

        captured = capsys.readouterr()
        assert "already prepared" in captured.out

    def test_add_race(self, sample_tournament, sample_track):
        from src.models.race import Race

        service = PreparationService(sample_tournament)
        sample_track.prepare()

        race = Race(numb=1, track=sample_track, start_time=datetime.now())
        service.add_race(race)

        assert len(sample_tournament.races) == 1

    def test_add_race_unprepared_track(self, sample_tournament, sample_track):
        from src.models.race import Race

        service = PreparationService(sample_tournament)

        race = Race(numb=1, track=sample_track, start_time=datetime.now())
        with pytest.raises(ValidationError, match="not prepared"):
            service.add_race(race)

    def test_drawing(self, sample_tournament, sample_request):
        service = PreparationService(sample_tournament)
        service.tournament.requests.append(sample_request)

        service.drawing()
        assert sample_request.start_numb == 1

    def test_drawing_no_participants(self, sample_tournament, capsys):
        service = PreparationService(sample_tournament)
        service.drawing()

        captured = capsys.readouterr()
        assert "No participants registered" in captured.out

    def test_drawing_wrong_status(self, sample_tournament, sample_request):
        service = PreparationService(sample_tournament)
        service.tournament.requests.append(sample_request)
        service.tournament.status = TournamentStatus.IN_PROGRESS

        with pytest.raises(InvalidStatusError):
            service.drawing()

    def test_create_races(self, sample_tournament, sample_request):
        service = PreparationService(sample_tournament)
        sample_request.status = RequestStatus.APPROVED
        sample_tournament.requests.append(sample_request)
        sample_tournament.tracks.append(Mock())

        races = service.create_races(participants_per_race=10)

        assert len(races) == 1
        assert len(sample_tournament.races) == 1

    def test_create_races_no_approved(self, sample_tournament, sample_request, capsys):
        service = PreparationService(sample_tournament)
        sample_request.status = RequestStatus.PENDING
        sample_tournament.requests.append(sample_request)

        races = service.create_races()

        captured = capsys.readouterr()
        assert "No approved participants" in captured.out
        assert len(races) == 0


class TestCompetitionService:
    def test_start_race_no_participants(self, sample_tournament, sample_track):
        from src.models.race import Race

        service = CompetitionService(sample_tournament)
        race = Race(numb=1, track=sample_track, start_time=datetime.now(), requests=[])

        with pytest.raises(ValidationError, match="no participants"):
            service.start_race(race)

    def test_simulate_race(self, sample_tournament, sample_track, sample_request):
        from src.models.race import Race

        service = CompetitionService(sample_tournament)
        sample_request.status = RequestStatus.APPROVED
        race = Race(numb=1, track=sample_track, start_time=datetime.now(), requests=[sample_request])

        service.start_race(race)

        assert len(service.results) == 1
        assert service.results[0].place == 1
        assert service.results[0].points == 25

    def test_finish_race(self, sample_tournament, sample_track):
        from src.models.race import Race

        service = CompetitionService(sample_tournament)
        race = Race(numb=1, track=sample_track, start_time=datetime.now())

        service.finish_race(race)

    def test_get_results_by_race(self, sample_tournament, sample_track, sample_request):
        from src.models.race import Race
        from src.models.race_result import RaceResult
        from datetime import time

        service = CompetitionService(sample_tournament)
        race1 = Race(numb=1, track=sample_track, start_time=datetime.now())
        race2 = Race(numb=2, track=sample_track, start_time=datetime.now())

        result1 = RaceResult(race=race1, request=sample_request, finish_time=time(0, 1), place=1, points=25)
        result2 = RaceResult(race=race2, request=sample_request, finish_time=time(0, 2), place=1, points=25)

        service.results = [result1, result2]

        race1_results = service.get_results_by_race(race1)
        assert len(race1_results) == 1
        assert race1_results[0] == result1


class TestJudgingService:
    def test_add_judge(self, sample_tournament, sample_judge):
        service = JudgingService(sample_tournament)
        initial_count = len(service.judges)

        service.add_judge(sample_judge)

        assert len(service.judges) == initial_count + 1
        assert sample_judge in service.judges

    def test_evaluate_race(self, sample_tournament, sample_track, sample_request):
        from src.models.race import Race
        from src.models.race_result import RaceResult
        from datetime import time

        service = JudgingService(sample_tournament)
        service.add_judge(Mock())

        race = Race(numb=1, track=sample_track, start_time=datetime.now())
        results = [
            RaceResult(race=race, request=sample_request, finish_time=time(0, 1), place=1, points=25)
        ]

        service.evaluate_race(race, results)

        assert len(service.results) == 1

    def test_evaluate_race_no_judges(self, sample_tournament, sample_track, sample_request, capsys):
        from src.models.race import Race
        from src.models.race_result import RaceResult
        from datetime import time

        service = JudgingService(sample_tournament)

        race = Race(numb=1, track=sample_track, start_time=datetime.now())
        results = [
            RaceResult(race=race, request=sample_request, finish_time=time(0, 1), place=1, points=25)
        ]

        service.evaluate_race(race, results)

        captured = capsys.readouterr()
        assert "No judges available" in captured.out
        assert len(service.results) == 0

    def test_get_final_results(self, sample_tournament, sample_track, sample_request):
        from src.models.race import Race
        from src.models.race_result import RaceResult
        from datetime import time

        service = JudgingService(sample_tournament)
        race = Race(numb=1, track=sample_track, start_time=datetime.now())

        results = [
            RaceResult(race=race, request=sample_request, finish_time=time(0, 1), place=1, points=25),
            RaceResult(race=race, request=sample_request, finish_time=time(0, 2), place=2, points=18),
        ]
        service.results = results

        final = service.get_final_results()
        assert len(final) == 2

    def test_award_prizes_no_results(self, sample_tournament, capsys):
        service = JudgingService(sample_tournament)

        service.award_prizes()

        captured = capsys.readouterr()
        assert "No results available" in captured.out


class TestTicketService:
    def test_create_tickets(self, sample_tournament):
        service = TicketService(sample_tournament)
        tickets = service.create_tickets(quantity=10, price=50.0)

        assert len(tickets) == 10
        assert len(service.tickets) == 10
        assert service._next_ticket_id == 11

        for i, ticket in enumerate(tickets):
            assert ticket.ticket_id == i + 1
            assert ticket.price == 50.0
            assert ticket.is_sold is False

    def test_create_tickets_invalid_quantity(self, sample_tournament):
        service = TicketService(sample_tournament)

        with pytest.raises(ValidationError, match="Invalid quantity"):
            service.create_tickets(quantity=0, price=50.0)

    def test_create_tickets_negative_price(self, sample_tournament):
        service = TicketService(sample_tournament)

        with pytest.raises(ValidationError, match="Invalid price"):
            service.create_tickets(quantity=10, price=-10.0)

    def test_sell_ticket(self, sample_tournament):
        service = TicketService(sample_tournament)
        service.create_tickets(quantity=5, price=50.0)

        result = service.sell_ticket(ticket_id=1, owner_name="John Doe")

        assert result is True
        ticket = service.find_ticket(1)
        assert ticket.is_sold is True
        assert ticket.owner_name == "John Doe"

    def test_sell_ticket_not_found(self, sample_tournament):
        service = TicketService(sample_tournament)

        with pytest.raises(NotFoundError, match="not found"):
            service.sell_ticket(ticket_id=999, owner_name="John")

    def test_sell_already_sold_ticket(self, sample_tournament):
        service = TicketService(sample_tournament)
        service.create_tickets(quantity=5, price=50.0)
        service.sell_ticket(ticket_id=1, owner_name="John")

        result = service.sell_ticket(ticket_id=1, owner_name="Jane")

        assert result is False

    def test_sell_ticket_empty_owner(self, sample_tournament):
        service = TicketService(sample_tournament)
        service.create_tickets(quantity=5, price=50.0)

        with pytest.raises(ValidationError, match="cannot be empty"):
            service.sell_ticket(ticket_id=1, owner_name="")

    def test_find_ticket(self, sample_tournament):
        service = TicketService(sample_tournament)
        service.create_tickets(quantity=5, price=50.0)

        ticket = service.find_ticket(3)
        assert ticket is not None
        assert ticket.ticket_id == 3

        ticket = service.find_ticket(999)
        assert ticket is None

    def test_get_available_tickets(self, sample_tournament):
        service = TicketService(sample_tournament)
        service.create_tickets(quantity=5, price=50.0)
        service.sell_ticket(1, "John")

        available = service.get_available_tickets()
        assert len(available) == 4
        assert all(not t.is_sold for t in available)

    def test_get_sold_tickets(self, sample_tournament):
        service = TicketService(sample_tournament)
        service.create_tickets(quantity=5, price=50.0)
        service.sell_ticket(1, "John")
        service.sell_ticket(2, "Jane")

        sold = service.get_sold_tickets()
        assert len(sold) == 2
        assert all(t.is_sold for t in sold)

    def test_get_revenue(self, sample_tournament):
        service = TicketService(sample_tournament)
        service.create_tickets(quantity=3, price=50.0)
        service.sell_ticket(1, "John")
        service.sell_ticket(2, "Jane")

        revenue = service.get_revenue()
        assert revenue == 100.0