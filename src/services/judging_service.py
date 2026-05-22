from __future__ import annotations
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.race import Race
    from src.models.race_result import RaceResult
    from src.models.tournament import Tournament
    from src.models.person import Judge


class JudgingService:
    """Служба судейства"""

    def __init__(self, tournament: Tournament):
        self.tournament = tournament
        self.judges: List[Judge] = tournament.judges
        self.results: List[RaceResult] = []

    def add_judge(self, judge: Judge) -> None:
        """Добавить судью на турнир"""
        self.judges.append(judge)
        print(f"Judge {judge.name} added to tournament")

    def evaluate_race(self, race: Race, results: List[RaceResult]) -> None:
        """Оценить забег"""
        if not self.judges:
            print("No judges available for evaluation")
            return

        print(f"\n--- Evaluation of Race {race.numb} ---")
        for result in sorted(results, key=lambda r: r.place):
            print(f"Place {result.place}: {result.request.participant.name} - {result.points} points")
            self.results.append(result)

    def get_final_results(self) -> List[RaceResult]:
        """Получить финальные результаты"""
        return sorted(self.results, key=lambda r: (r.place, -r.points))

    def award_prizes(self) -> None:
        """Наградить победителей"""
        if not self.results:
            print("No results available")
            return

        best_results = sorted(self.results, key=lambda r: r.points, reverse=True)[:3]

        print("\n=== PRIZE AWARDING ===")
        for i, result in enumerate(best_results, 1):
            prize_amount = self.tournament.prize.get_prize_for_place(i)
            print(f"Place {i}: {result.request.participant.name} on {result.request.horse.nickname}")
            print(f"  Prize: {prize_amount:.2f}")