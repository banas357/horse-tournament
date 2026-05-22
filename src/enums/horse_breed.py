from enum import Enum


class HorseBreed(Enum):
    THOROUGHBRED = "Thoroughbred"
    ARABIAN = "Arabian"
    QUARTER = "Quarter Horse"
    APPALOOSA = "Appaloosa"
    MORGAN = "Morgan"
    MUSTANG = "Mustang"
    FRIESIAN = "Friesian"
    HANOVERIAN = "Hanoverian"
    ANDALUSIAN = "Andalusian"
    SHIRE = "Shire"
    OTHER = "Other"

    def __str__(self):
        return self.value

    @classmethod
    def get_choices(cls):
        """Вернуть список всех пород для отображения в меню"""
        choices = []
        for i, member in enumerate(cls, 1):
            choices.append(f"    {i}. {member.value}")
        return "\n".join(choices)