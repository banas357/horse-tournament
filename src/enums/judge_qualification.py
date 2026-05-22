from enum import Enum


class JudgeQualification(Enum):
    THIRD = "Third Category"
    SECOND = "Second Category"
    FIRST = "First Category"
    INTERNATIONAL = "International Category"
    HIGHEST = "Highest Category"

    def __str__(self):
        return self.value