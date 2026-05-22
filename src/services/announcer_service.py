from typing import Dict, List, Any
from src.models.person import Person, Participant


class Announcer:
    def __init__(self) -> None:
        self.listeners: Dict[str, List[Person]] = {}

    def subscribe(self, event: str, listener: Person) -> None:
        if event not in self.listeners:
            self.listeners[event] = []
        if listener not in self.listeners[event]:
            self.listeners[event].append(listener)

    def unsubscribe(self, event: str, listener: Person) -> None:
        if event in self.listeners and listener in self.listeners[event]:
            self.listeners[event].remove(listener)

    def notify(self, event: str, data: Any) -> None:
        if event in self.listeners:
            for listener in self.listeners[event]:
                listener.update(data)


class CompetitionAnnouncer(Announcer):
    def __init__(self) -> None:
        super().__init__()
        self.participants: Dict[str, List[Participant]] = {}

    def subscribe_participant(self, event: str, participant: Participant) -> None:
        """Подписать участника на событие"""
        if event not in self.participants:
            self.participants[event] = []
        if participant not in self.participants[event]:
            self.participants[event].append(participant)
        self.subscribe(event, participant)

    def notify_participants(self, data: Any, event: str = "start_of_race") -> None:
        """Уведомить участников о событии"""
        self.notify(event, data)