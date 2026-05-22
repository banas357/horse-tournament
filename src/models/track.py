from dataclasses import dataclass
from src.enums.track_surface import TrackSurface
from src.common.exceptions import ValidationError


@dataclass
class Track:
    name: str
    length: int
    surface: TrackSurface = TrackSurface.DIRT
    _readiness_status: bool = False

    def __post_init__(self):
        """Валидация данных трассы"""
        if len(self.name) > 50:
            raise ValidationError("Track name too long (max 50 characters)")

        if self.length <= 0:
            raise ValidationError(f"Invalid track length: {self.length}. Must be > 0")

        if self.length > 10000:
            raise ValidationError(f"Track length too long: {self.length}. Max 10000 meters")

    @property
    def readiness_status(self) -> bool:
        return self._readiness_status

    @readiness_status.setter
    def readiness_status(self, value: bool) -> None:
        if not isinstance(value, bool):
            raise ValidationError("readiness_status must be boolean")
        self._readiness_status = value

    def prepare(self) -> None:
        """Подготовить трассу"""
        self._readiness_status = True