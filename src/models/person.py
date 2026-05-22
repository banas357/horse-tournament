from dataclasses import dataclass, field
from typing import List
from src.enums.participant_rank import ParticipantRank
from src.enums.judge_qualification import JudgeQualification
from src.common.exceptions import ValidationError


@dataclass
class Person:
    name: str
    age: int
    notifications: List[str] = field(default_factory=list)

    def __post_init__(self):
        """Валидация данных"""
        if not self.name or not self.name.strip():
            raise ValidationError("Person name cannot be empty")

        if len(self.name) > 100:
            raise ValidationError("Person name too long (max 100 characters)")

        if self.age < 0:
            raise ValidationError(f"Invalid age: {self.age}. Age must be >= 0")

        if self.age > 150:
            raise ValidationError(f"Invalid age: {self.age}. Age must be <= 150")

    def update(self, data) -> None:
        """Метод для обратной связи от аннонсера"""
        self.notifications.append(data)
        print(f"{self.name} received: {data}")


@dataclass
class Participant(Person):
    rating: float = 0.0
    rank: ParticipantRank = ParticipantRank.NOVICE

    def __post_init__(self):
        """Валидация данных участника"""
        super().__post_init__()

        if self.rating < 0:
            raise ValidationError(f"Invalid rating: {self.rating}")


@dataclass
class Judge(Person):
    qualification: JudgeQualification = JudgeQualification.THIRD