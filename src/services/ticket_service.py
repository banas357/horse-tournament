from typing import List, Optional
from src.models.ticket import Ticket
from src.models.tournament import Tournament
from src.common.exceptions import ValidationError, NotFoundError


class TicketService:
    """Служба продажи билетов"""

    def __init__(self, tournament: Tournament):
        self.tournament = tournament
        self.tickets: List[Ticket] = []
        self._next_ticket_id = 1

    def create_tickets(self, quantity: int, price: float) -> List[Ticket]:
        """Создать билеты на турнир"""
        if quantity <= 0:
            raise ValidationError(f"Invalid quantity: {quantity}. Must be > 0")

        if price < 0:
            raise ValidationError(f"Invalid price: {price}. Price cannot be negative")

        tickets = []
        start_place = len(self.tickets) + 1

        for i in range(quantity):
            ticket = Ticket(
                ticket_id=self._next_ticket_id,
                price=price,
                place=start_place + i,
                row=((start_place + i - 1) // 20) + 1
            )
            self.tickets.append(ticket)
            tickets.append(ticket)
            self._next_ticket_id += 1

        print(f"Created {quantity} tickets for {self.tournament.name}")
        return tickets

    def sell_ticket(self, ticket_id: int, owner_name: str) -> bool:
        """Продать билет"""
        if not owner_name or not owner_name.strip():
            raise ValidationError("Owner name cannot be empty")
        
        ticket = self.find_ticket(ticket_id)
        if not ticket:
            raise NotFoundError(f"Ticket {ticket_id} not found")

        if ticket.is_sold:
            print(f"Ticket {ticket_id} is already sold")
            return False

        ticket.is_sold = True
        ticket.owner_name = owner_name
        print(f"Ticket {ticket_id} sold to {owner_name} for {ticket.price:.2f}")
        return True

    def find_ticket(self, ticket_id: int) -> Optional[Ticket]:
        """Найти билет по ID"""
        for ticket in self.tickets:
            if ticket.ticket_id == ticket_id:
                return ticket
        return None

    def get_available_tickets(self) -> List[Ticket]:
        """Получить доступные билеты"""
        return [t for t in self.tickets if not t.is_sold]

    def get_sold_tickets(self) -> List[Ticket]:
        """Получить проданные билеты"""
        return [t for t in self.tickets if t.is_sold]

    def get_revenue(self) -> float:
        """Получить выручку от продажи билетов"""
        return sum(t.price for t in self.tickets if t.is_sold)