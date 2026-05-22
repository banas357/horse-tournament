from enum import Enum


class ParticipantRank(Enum):
    NOVICE = "Novice"
    AMATEUR = "Amateur"
    PROFESSIONAL = "Professional"
    EXPERT = "Expert"

    def __str__(self):
        return self.value