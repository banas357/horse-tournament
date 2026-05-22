from enum import Enum


class TrackSurface(Enum):
    DIRT = "Dirt"
    TURF = "Turf"
    SYNTHETIC = "Synthetic"

    def __str__(self):
        return self.value