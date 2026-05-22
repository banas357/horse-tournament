import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, date, timedelta
from src.models.tournament import Tournament
from src.models.prize import Prize
from src.models.person import Participant, Judge
from src.models.horse import Horse
from src.models.request import Request
from src.enums.horse_breed import HorseBreed
from src.enums.participant_rank import ParticipantRank
from src.enums.request_status import RequestStatus
from src.enums.judge_qualification import JudgeQualification
from src.enums.track_surface import TrackSurface
from src.enums.tournament_status import TournamentStatus
from src.models.track import Track
from src.services.registration_service import RegistrationService
from src.services.preparation_service import PreparationService
from src.services.competition_service import CompetitionService
from src.services.judging_service import JudgingService
from src.services.ticket_service import TicketService
from src.common.exceptions import (
    RegistrationError, ValidationError, NotFoundError,
    InvalidStatusError, DuplicateError
)

from src.common.validator import InputValidator, Validator


class HorseTournamentCLI:
    """CLI для управления турниром по конным скачкам"""

    # Константы для валидации
    MIN_RIDER_AGE = 16
    MAX_RIDER_AGE = 100
    MIN_HORSE_AGE = 1
    MAX_HORSE_AGE = 40
    MAX_RATING = 3000
    MIN_TRACK_LENGTH = 100
    MAX_TRACK_LENGTH = 10000
    MAX_TICKETS = 10000
    MAX_JUDGES = 20
    MAX_TRACKS = 10
    MAX_PARTICIPANTS_PER_RACE = 20
    DEFAULT_PARTICIPANTS_PER_RACE = 10

    def __init__(self):
        self.tournament = None
        self.registration_service = None
        self.preparation_service = None
        self.competition_service = None
        self.judging_service = None
        self.ticket_service = None
        self.input_validator = InputValidator()
        self.validator = Validator()



    def run(self):
        """Запуск CLI"""
        self.print_welcome()

        try:
            self.create_tournament()
        except ValidationError as e:
            print(f"\nError creating tournament: {e}")
            print("Please restart the program.")
            return

        while True:
            self.print_tournament_menu()
            choice = input("\nSelect action: ").strip()

            try:
                match choice:
                    case "1":
                        self.register_participant()
                    case "2":
                        self.manage_requests()
                    case "3":
                        self.prepare_tournament()
                    case "4":
                        self.run_competition()
                    case "5":
                        self.judge_results()
                    case "6":
                        self.sell_tickets()
                    case "7":
                        self.show_statistics()
                    case "8":
                        print("Goodbye!")
                        break
                    case _:
                        print("Invalid choice. Try again.")
            except ValidationError as e:
                print(f"\nValidation error: {e}")
                self.wait_for_enter()
            except RegistrationError as e:
                print(f"\nRegistration error: {e}")
                self.wait_for_enter()
            except NotFoundError as e:
                print(f"\nNot found: {e}")
                self.wait_for_enter()
            except InvalidStatusError as e:
                print(f"\nInvalid status: {e}")
                self.wait_for_enter()
            except DuplicateError as e:
                print(f"\nDuplicate error: {e}")
                self.wait_for_enter()
            except ValueError as e:
                print(f"\nInvalid input: {e}")
                self.wait_for_enter()
            except Exception as e:
                print(f"\nUnexpected error: {e}")
                self.wait_for_enter()

    def wait_for_enter(self):
        """Дождитесь нажатия пользователем клавиши Enter"""
        input("\nPress Enter to continue.")

    def print_welcome(self):
        """Приветствие"""
        print()
        print("HORSE TOURNAMENT MANAGEMENT SYSTEM")
        print()

    def print_tournament_menu(self):
        """Показать меню турнира"""
        if self.tournament:
            print(f"\nCurrent tournament: {self.tournament.name} (Status: {self.tournament.status})")
        print("\n" + "-" * 40)
        print("1. Register participant")
        print("2. Manage requests (approve/reject)")
        print("3. Prepare track and drawing")
        print("4. Run competition")
        print("5. Judging and evaluation")
        print("6. Sell tickets")
        print("7. Tournament statistics")
        print("8. Exit")
        print("-" * 40)

    def create_tournament(self):
        """Создание турнира"""
        print("\n--- CREATE NEW TOURNAMENT ---")

        name = self.input_validator.get_string("Tournament name: ", "Tournament name", min_len=1, max_len=100)
        start_date = self.input_validator.get_date("Start date (YYYY-MM-DD): ", "Start date")
        end_date = self.input_validator.get_date("End date (YYYY-MM-DD): ", "End date")

        self.validator.validate_dates(start_date, end_date)

        prize_amount = self.input_validator.get_float("Prize fund: ", "Prize fund", min_val=0)

        prize = Prize(total_amount=prize_amount)

        self.tournament = Tournament(
            name=name,
            start_time=start_date,
            end_time=end_date,
            prize=prize
        )

        self.registration_service = RegistrationService(self.tournament)
        self.preparation_service = PreparationService(self.tournament)
        self.competition_service = CompetitionService(self.tournament)
        self.judging_service = JudgingService(self.tournament)
        self.ticket_service = TicketService(self.tournament)

        self.add_tracks()
        self.add_judges()

        print(f"\nTournament '{name}' successfully created!")

    def add_tracks(self):
        """Добавить трассы"""
        print("\n--- ADD TRACKS ---")
        num_tracks = self.input_validator.get_int(
            "How many tracks to add? ", "Number of tracks",
            min_val=1, max_val=self.MAX_TRACKS
        )

        for i in range(num_tracks):
            print(f"\nTrack #{i + 1}:")
            name = self.input_validator.get_string("  Track name: ", "Track name", min_len=1, max_len=50)
            length = self.input_validator.get_int(
                "  Length (meters): ", "Track length",
                min_val=self.MIN_TRACK_LENGTH, max_val=self.MAX_TRACK_LENGTH
            )

            surfaces = [TrackSurface.DIRT, TrackSurface.TURF, TrackSurface.SYNTHETIC]

            surface = self.input_validator.get_choice_by_number("  Choose surface (1-3): ", surfaces, "Surface")

            track = Track(name=name, length=length, surface=surface)
            self.tournament.tracks.append(track)

        print(f"Added {num_tracks} tracks")

    def add_judges(self):
        """Добавить судей"""
        print("\n--- ADD JUDGES ---")
        num_judges = self.input_validator.get_int(
            "How many judges to add? ", "Number of judges",
            min_val=1, max_val=self.MAX_JUDGES
        )

        qualifications = [
            JudgeQualification.THIRD,
            JudgeQualification.SECOND,
            JudgeQualification.FIRST,
            JudgeQualification.INTERNATIONAL,
            JudgeQualification.HIGHEST
        ]

        for i in range(num_judges):
            print(f"\nJudge #{i + 1}:")
            name = self.input_validator.get_string("  Judge name: ", "Judge name", min_len=1, max_len=100)
            age = self.input_validator.get_int(
                "  Age: ", "Judge age",
                min_val=self.MIN_RIDER_AGE, max_val=self.MAX_RIDER_AGE
            )

            qual_choice = self.input_validator.get_choice_by_number(
                "  Choose qualification (1-5): ", qualifications, "Qualification"
            )

            judge = Judge(name=name, age=age, qualification=qual_choice)
            self.judging_service.add_judge(judge)

    def register_participant(self):
        """Регистрация участника"""
        if not self.registration_service:
            print("Create tournament first!")
            return

        if self.tournament.status != TournamentStatus.REGISTRATION:
            print(f"Cannot register: Tournament status is {self.tournament.status}")
            return

        print("\n--- REGISTER PARTICIPANT ---")

        print("\nRider data:")
        rider_name = self.input_validator.get_string("  Name: ", "Rider name", min_len=1, max_len=100)
        age = self.input_validator.get_int(
            "  Age: ", "Rider age",
            min_val=self.MIN_RIDER_AGE, max_val=self.MAX_RIDER_AGE
        )
        rating = self.input_validator.get_float(
            "  Rating (0-3000): ", "Rating",
            min_val=0, max_val=self.MAX_RATING
        )

        print("  Rank options:")
        rank_options = [
            ParticipantRank.NOVICE,
            ParticipantRank.AMATEUR,
            ParticipantRank.PROFESSIONAL,
            ParticipantRank.EXPERT
        ]

        rank = self.input_validator.get_choice_by_number("  Choose rank (1-4): ", rank_options, "Rank")

        participant = Participant(
            name=rider_name, age=age,
            rating=rating, rank=rank
        )

        print("\nHorse data:")
        horse_id = self.input_validator.get_int("  Chip number: ", "Chip number", min_val=1)
        nickname = self.input_validator.get_string("  Nickname: ", "Horse nickname", min_len=1, max_len=50)
        horse_age = self.input_validator.get_int(
            "  Age: ", "Horse age",
            min_val=self.MIN_HORSE_AGE, max_val=self.MAX_HORSE_AGE
        )

        print("\n  Horse breeds:")
        print(HorseBreed.get_choices())

        breeds_list = list(HorseBreed)
        breed_choice = self.input_validator.get_int(
            f"  Choose breed (1-{len(breeds_list)}): ", "Breed choice",
            min_val=1, max_val=len(breeds_list)
        )
        breed = breeds_list[breed_choice - 1]

        horse = Horse(
            numb=horse_id, nickname=nickname,
            age=horse_age, breed=breed, owner_name=rider_name
        )

        request = Request(
            tournament=self.tournament,
            participant=participant,
            horse=horse
        )

        try:
            self.registration_service.add_request(request)
            print(f"\nRequest created for {rider_name} with status: {request.status}")

            approve = self.input_validator.get_yes_no("Approve request now? (y/n): ", default=False)
            if approve:
                self.registration_service.approve_request(request)
        except (RegistrationError, DuplicateError, ValidationError) as e:
            print(f"Error: {e}")

    def prepare_tournament(self):
        """Подготовка турнира"""
        if not self.preparation_service:
            print("Create tournament first!")
            return

        if self.tournament.status == TournamentStatus.COMPLETED:
            print("\nTournament is already completed!")
            reset = self.input_validator.get_yes_no(
                "Do you want to reset the tournament and start over? (y/n): ",
                default=False
            )
            if reset:
                self.reset_tournament()
            else:
                return

        if not self.registration_service.has_approved_participants():
            print("\nCannot prepare tournament: No approved participants!")
            print("Please register and approve at least one participant first.")
            print("Use option 2 to manage requests.")
            return

        if self.tournament.status != TournamentStatus.REGISTRATION:
            print(f"Cannot prepare: Tournament status is {self.tournament.status}")
            overwrite = self.input_validator.get_yes_no(
                "Do you want to reset and prepare anyway? (y/n): ",
                default=False
            )
            if not overwrite:
                return

            self.tournament.status = TournamentStatus.REGISTRATION
            self.tournament.races.clear()
            self.reset_competition()

            for req in self.tournament.requests:
                req.start_numb = 0

            print("\nTournament has been reset to registration phase.")
            print("Please run preparation again from the beginning.\n")
            return

        print("\n--- PREPARE TOURNAMENT ---")

        print("\n1. Preparing tracks:")
        for track in self.tournament.tracks:
            try:
                self.preparation_service.prepare_track(track)
            except ValidationError as e:
                print(f"  Error preparing track {track.name}: {e}")

        print("\n2. Drawing:")
        try:
            self.preparation_service.drawing()
        except (InvalidStatusError, ValidationError) as e:
            print(f"  Error during drawing: {e}")
            return

        self.tournament.status = TournamentStatus.PREPARATION

        print("\n3. Creating races:")

        self.tournament.races.clear()
        self.reset_competition()

        participants_per_race = self.input_validator.get_optional_int(
            "Participants per race (default 10): ",
            self.DEFAULT_PARTICIPANTS_PER_RACE,
            "Participants per race",
            min_val=1,
            max_val=self.MAX_PARTICIPANTS_PER_RACE
        )

        try:
            races = self.preparation_service.create_races(participants_per_race)
        except (ValidationError, InvalidStatusError) as e:
            print(f"  Error creating races: {e}")
            return

        total_races = len(races)
        if total_races == 0:
            print("No races created")
            return

        tournament_start = self.tournament.start_time
        tournament_end = self.tournament.end_time

        days_between = (tournament_end - tournament_start).days + 1

        if total_races <= days_between:
            for i, race in enumerate(races):
                race_date = tournament_start + timedelta(days=i)
                race.start_time = datetime(race_date.year, race_date.month, race_date.day, 14, 0)
                print(f"  Race {race.numb} scheduled for {race.start_time}")
        else:
            races_per_day = (total_races + days_between - 1) // days_between
            race_index = 0
            for day in range(days_between):
                current_date = tournament_start + timedelta(days=day)
                for j in range(races_per_day):
                    if race_index >= total_races:
                        break
                    race = races[race_index]
                    race_hour = 10 + (j * 2)
                    if race_hour < 20:
                        race.start_time = datetime(
                            current_date.year, current_date.month, current_date.day,
                            race_hour, 0
                        )
                        print(f"  Race {race.numb} scheduled for {race.start_time}")
                    race_index += 1

        print(f"\nCreated {total_races} races from {tournament_start} to {tournament_end}")

    def reset_tournament(self):
        """Полностью сбросить текущий турнир (очистить все данные)"""
        print("\n--- RESET TOURNAMENT ---")

        confirm = self.input_validator.get_yes_no(
            "Are you sure? This will delete ALL participants, races, tickets, and results. (y/n): ",
            default=False
        )

        if not confirm:
            print("Reset cancelled.")
            return

        self.tournament.requests.clear()
        self.tournament.races.clear()
        self.tournament.tracks.clear()
        self.tournament.judges.clear()
        self.tournament.status = TournamentStatus.REGISTRATION

        self.reset_competition()

        if self.ticket_service:
            self.ticket_service.tickets.clear()
            self.ticket_service._next_ticket_id = 1

        print("\nTournament has been reset to initial state!")
        print("You can now add new tracks, judges, and participants.")

        add_tracks = self.input_validator.get_yes_no("Do you want to add new tracks? (y/n): ", default=True)
        if add_tracks:
            self.add_tracks()

        add_judges = self.input_validator.get_yes_no("Do you want to add new judges? (y/n): ", default=True)
        if add_judges:
            self.add_judges()

    def reset_competition(self):
        """Сбросить результаты соревнований"""
        if self.competition_service:
            self.competition_service.results.clear()
        if self.judging_service:
            self.judging_service.results.clear()

    def run_competition(self):
        """Проведение соревнований"""
        if not self.competition_service:
            print("Create tournament first!")
            return

        if not self.registration_service.has_approved_participants():
            print("\nCannot run competition: No approved participants!")
            print("Please register and approve participants first.")
            return

        if not self.tournament.races:
            print("No races prepared! Please prepare tournament first (option 3).")
            return

        if self.tournament.status != TournamentStatus.PREPARATION:
            print(f"Tournament status is {self.tournament.status}")
            if self.tournament.status == TournamentStatus.COMPLETED:
                print("Tournament has already been completed!")
            elif self.tournament.status == TournamentStatus.IN_PROGRESS:
                print("Competition is already in progress!")
            return

        self.tournament.status = TournamentStatus.IN_PROGRESS

        print("\n--- RUN COMPETITION ---")

        if self.competition_service.results:
            print("Competition has already been run!")
            print("Use 'Prepare track and drawing' first to reset and run again.")
            return

        races = self.tournament.races
        if not races:
            print("No races to run!")
            return

        for race in races:
            print(f"\n--- RACE {race.numb} ---")
            input("Press Enter to start the race")
            try:
                self.competition_service.start_race(race)
                input("Press Enter to finish the race")
                self.competition_service.finish_race(race)
            except (ValidationError, InvalidStatusError) as e:
                print(f"  Error during race: {e}")
                break

        if self.competition_service.results:
            print(f"\nCompetition completed! {len(self.competition_service.results)} results recorded.")

    def judge_results(self):
        """Судейство и оценка"""
        if not self.judging_service:
            print("Create tournament first!")
            return

        print("\n--- JUDGING AND EVALUATION ---")

        results = self.competition_service.results if self.competition_service else []
        if not results:
            print("No results to evaluate! Run competition first (option 4).")
            return

        if self.judging_service.results:
            print("Results have already been evaluated!")
            overwrite = self.input_validator.get_yes_no(
                "Overwrite previous evaluation? (y/n): ",
                default=False
            )
            if not overwrite:
                print("Keeping previous evaluation.")
                return
            self.judging_service.results.clear()

        races_dict = {}
        for result in results:
            race_num = result.race.numb
            if race_num not in races_dict:
                races_dict[race_num] = []
            races_dict[race_num].append(result)

        for race_num, race_results in races_dict.items():
            race = race_results[0].race
            try:
                self.judging_service.evaluate_race(race, race_results)
            except ValidationError as e:
                print(f"  Error evaluating race {race_num}: {e}")

        self.judging_service.award_prizes()
        self.tournament.status = TournamentStatus.COMPLETED

    def print_sell_tickets_menu(self):
        """Показать меню продажи билетов"""
        print("\n--- SELL TICKETS ---")
        print("\n1. Create tickets")
        print("2. Sell ticket")
        print("3. Show available tickets")
        print("4. Show sold tickets")
        print("5. Show revenue")
        print("6. Back to main menu")

    def sell_tickets(self):
        """Продажа билетов"""
        if not self.ticket_service:
            print("Create tournament first!")
            return

        while True:
            self.print_sell_tickets_menu()
            choice = input("Select action (1-6): ").strip()

            try:
                match choice:
                    case "1":
                        quantity = self.input_validator.get_int(
                            "Quantity: ", "Quantity",
                            min_val=1, max_val=self.MAX_TICKETS
                        )
                        price = self.input_validator.get_float("Ticket price: ", "Price", min_val=0)
                        self.ticket_service.create_tickets(quantity, price)
                        print(f"Created {quantity} tickets")
                    case "2":
                        ticket_id = self.input_validator.get_int("Ticket ID: ", "Ticket ID", min_val=1)
                        owner = self.input_validator.get_string("Buyer name: ", "Buyer name", min_len=1, max_len=100)
                        if self.ticket_service.sell_ticket(ticket_id, owner):
                            print(f"Ticket {ticket_id} sold to {owner}")
                    case "3":
                        tickets = self.ticket_service.get_available_tickets()
                        print(f"\nAvailable tickets ({len(tickets)}):")
                        if tickets:
                            for t in tickets[:20]:
                                print(f"  ID: {t.ticket_id}, Row: {t.row}, Place: {t.place}, Price: {t.price:.2f}")
                            if len(tickets) > 20:
                                print(f"  ... and {len(tickets) - 20} more")
                        else:
                            print("  No available tickets")
                    case "4":
                        tickets = self.ticket_service.get_sold_tickets()
                        print(f"\nSold tickets ({len(tickets)}):")
                        if tickets:
                            for t in tickets:
                                print(f"  ID: {t.ticket_id}, Owner: {t.owner_name}, Price: {t.price:.2f}")
                        else:
                            print("  No sold tickets")
                    case "5":
                        revenue = self.ticket_service.get_revenue()
                        print(f"\nTotal ticket revenue: {revenue:.2f}")
                    case "6":
                        break
                    case _:
                        print("  Invalid choice. Please enter a number from 1 to 6.")
            except (NotFoundError, ValidationError) as e:
                print(f"  Error: {e}")
            except ValueError as e:
                print(f"  Invalid input: {e}")

    def show_statistics(self):
        """Показать статистику"""
        if not self.tournament:
            print("Create tournament first!")
            return

        print("\n=== TOURNAMENT STATISTICS ===")
        print(f"Name: {self.tournament.name}")
        print(f"Dates: {self.tournament.start_time} - {self.tournament.end_time}")
        print(f"Status: {self.tournament.status}")
        print(f"Prize fund: {self.tournament.prize.total_amount:.2f}")
        print(f"\nParticipants: {len(self.tournament.requests)}")

        approved = [r for r in self.tournament.requests if r.status == RequestStatus.APPROVED]
        pending = [r for r in self.tournament.requests if r.status == RequestStatus.PENDING]
        rejected = [r for r in self.tournament.requests if r.status == RequestStatus.REJECTED]

        print(f"  Approved: {len(approved)}")
        print(f"  Pending: {len(pending)}")
        print(f"  Rejected: {len(rejected)}")

        if approved:
            print("\nApproved participants:")
            for req in approved[:10]:
                print(
                    f"  - {req.participant.name} ({req.participant.rank}) on {req.horse.nickname} ({req.horse.breed})")
            if len(approved) > 10:
                print(f"  ... and {len(approved) - 10} more")

        print(f"\nTracks: {len(self.tournament.tracks)}")
        for track in self.tournament.tracks:
            status = "Ready" if track.readiness_status else "Not ready"
            print(f"  - {track.name}: {track.length}m, {track.surface.value}, {status}")

        if self.tournament.judges:
            print(f"\nJudges: {len(self.tournament.judges)}")
            for judge in self.tournament.judges[:5]:
                print(f"  - {judge.name} ({judge.qualification})")

        if self.competition_service and self.competition_service.results:
            unique_races = len(set(r.race for r in self.competition_service.results))
            print(f"\nRaces held: {unique_races}")
            print("Best results:")
            best = sorted(self.competition_service.results, key=lambda r: r.points, reverse=True)[:3]
            for i, result in enumerate(best, 1):
                print(f"  {i}. {result.request.participant.name} - {result.points} points")

        if self.ticket_service:
            revenue = self.ticket_service.get_revenue()
            sold = len(self.ticket_service.get_sold_tickets())
            available = len(self.ticket_service.get_available_tickets())
            print(f"\nTickets:")
            print(f"  Sold: {sold}")
            print(f"  Available: {available}")
            print(f"  Total revenue: {revenue:.2f}")

        self.wait_for_enter()

    def print_manage_request_menu(self):
        """Показать меню турнира"""
        print("\n" + "-" * 40)
        print("\n  a. Approve all")
        print("  b. Reject all")
        print("  c. Select specific request")
        print("  d. Back to main menu")
        print("-" * 40)

    def manage_requests(self):
        """Управление заявками (одобрение/отклонение)"""
        if not self.registration_service:
            print("Create tournament first!")
            return

        if self.tournament.status != TournamentStatus.REGISTRATION:
            print(f"Cannot manage requests: Tournament status is {self.tournament.status}")
            print("Requests can only be managed during registration phase.")
            return

        pending_requests = self.registration_service.get_pending_requests()

        if not pending_requests:
            print("\nNo pending requests to manage.")
            return

        print("\n--- MANAGE REQUESTS ---")

        while True:
            print(f"\nPending requests ({len(pending_requests)}):")
            for i, req in enumerate(pending_requests, 1):
                print(f"  {i}. {req.participant.name} (age: {req.participant.age}, rating: {req.participant.rating})")
                print(f"     Horse: {req.horse.nickname} ({req.horse.breed}), age: {req.horse.age}")
                print(f"     Owner: {req.horse.owner_name}")

            self.print_manage_request_menu()
            choice = input("\nChoose action (a/b/c/d): ").strip().lower()

            match choice:
                case "a":
                    for req in pending_requests:
                        try:
                            self.registration_service.approve_request(req)
                        except (RegistrationError, InvalidStatusError) as e:
                            print(f"  Error approving {req.participant.name}: {e}")
                    print(f"\nApproved {len(pending_requests)} requests!")
                    break

                case "b":
                    reason = input("Reason for rejection (optional): ").strip()
                    for req in pending_requests:
                        try:
                            self.registration_service.reject_request(req, reason)
                        except (RegistrationError, InvalidStatusError) as e:
                            print(f"  Error rejecting {req.participant.name}: {e}")
                    print(f"\nRejected {len(pending_requests)} requests!")
                    break

                case "c":
                    self._manage_specific_request(pending_requests)
                    pending_requests = self.registration_service.get_pending_requests()
                    if not pending_requests:
                        print("\nNo more pending requests!")
                        break

                case "d":
                    break

                case _:
                    print("Invalid choice. Try again.")

    def _manage_specific_request(self, pending_requests: list):
        """Управление конкретной заявкой"""
        while True:
            try:
                idx = input(f"\nEnter request number (1-{len(pending_requests)}): ").strip()
                if not idx:
                    print("  Please enter a number.")
                    continue

                idx_num = int(idx)
                if 1 <= idx_num <= len(pending_requests):
                    req = pending_requests[idx_num - 1]
                    print(f"\nRequest #{idx_num}:")
                    print(f"  Participant: {req.participant.name}")
                    print(f"  Age: {req.participant.age}")
                    print(f"  Rating: {req.participant.rating}")
                    print(f"  Rank: {req.participant.rank}")
                    print(f"  Horse: {req.horse.nickname}")
                    print(f"  Breed: {req.horse.breed}")
                    print(f"  Horse age: {req.horse.age}")
                    print(f"  Owner: {req.horse.owner_name}")

                    action = input("\nApprove or reject? (a/r): ").strip().lower()
                    match action:
                        case "a":
                            try:
                                self.registration_service.approve_request(req)
                                print(f"Request approved for {req.participant.name}")
                                return
                            except (RegistrationError, InvalidStatusError) as e:
                                print(f"Error: {e}")
                                return
                        case "r":
                            reason = input("Reason for rejection (optional): ").strip()
                            try:
                                self.registration_service.reject_request(req, reason)
                                print(f"Request rejected for {req.participant.name}")
                                return
                            except (RegistrationError, InvalidStatusError) as e:
                                print(f"Error: {e}")
                                return
                        case _:
                            print("Invalid choice. Enter 'a' for approve or 'r' for reject.")
                else:
                    print(f"Invalid number. Please enter 1-{len(pending_requests)}")
            except ValueError:
                print("Invalid input. Please enter a number.")


def main():
    cli = HorseTournamentCLI()
    try:
        cli.run()
    except KeyboardInterrupt:
        print("\n\nProgram terminated by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()