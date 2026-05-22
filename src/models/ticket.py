from dataclasses import dataclass
from typing import Optional
from src.common.exceptions import ValidationError


@dataclass
class Ticket:
    ticket_id: int
    price: float
    place: int
    row: int = 1
    is_sold: bool = False
    owner_name: Optional[str] = None

    def __post_init__(self):
        """Валидация данных билета"""
        if self.price < 0:
            raise ValidationError(f"Invalid price: {self.price}. Price cannot be negative")