from enum import Enum


class TournamentStatus(Enum):
    REGISTRATION = "Registration"
    PREPARATION = "Preparation"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"

    def __str__(self):
        return self.value