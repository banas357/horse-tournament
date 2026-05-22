# Horse Tournament Management System

Система управления конными турнирами с поддержкой регистрации участников, проведения соревнований, судейства и продажи билетов.

## Возможности

- Управление турнирами - создание турниров с призовым фондом, датами и трассами
- Регистрация участников - регистрация всадников и лошадей, обработка заявок
- Подготовка к соревнованиям - жеребьевка, создание забегов, подготовка трасс
- Проведение соревнований - симуляция забегов с автоматическим распределением очков
- Судейство - оценка результатов и награждение победителей
- Продажа билетов - создание, продажа и учет билетов
- Статистика - просмотр результатов и статистики турнира

## Требования

- Python 3.10 или выше
- Поддержка match-case синтаксиса (Python 3.10+)

## Установка и запуск

```bash
git clone <repository-url>
cd horse-tournament
python main.py
```

## Основное меню

1. Register participant - регистрация нового участника
2. Manage requests - одобрение/отклонение заявок
3. Prepare track and drawing - подготовка трасс и жеребьевка
4. Run competition - проведение забегов
5. Judging and evaluation - судейство и награждение
6. Sell tickets - продажа билетов
7. Tournament statistics - просмотр статистики
8. Exit - выход

## Пример работы

```python
from datetime import date
from src.models.tournament import Tournament
from src.models.prize import Prize
from src.models.person import Participant
from src.models.horse import Horse
from src.models.request import Request
from src.enums.horse_breed import HorseBreed
from src.enums.participant_rank import ParticipantRank

# Создание турнира
tournament = Tournament(
    name="Spring Championship 2024",
    start_time=date(2024, 5, 1),
    end_time=date(2024, 5, 5),
    prize=Prize(total_amount=10000)
)

# Регистрация участника
participant = Participant(name="John Doe", age=25, rating=1500, rank=ParticipantRank.PROFESSIONAL)
horse = Horse(numb=1, nickname="Thunder", age=5, breed=HorseBreed.THOROUGHBRED, owner_name="John Doe")
request = Request(tournament=tournament, participant=participant, horse=horse)

# Одобрение заявки
registration_service.approve_request(request)
```

## Структура проекта

```
src/
├── models/          # Модели данных (Tournament, Horse, Participant и др.)
├── services/        # Сервисы бизнес-логики
├── enums/           # Перечисления (статусы, породы, квалификации)
└── common/          # Общие утилиты (валидация, исключения)
```

## Основные сервисы

- RegistrationService - регистрация и обработка заявок
- PreparationService - подготовка трасс, жеребьевка, создание забегов
- CompetitionService - проведение забегов
- JudgingService - судейство и награждение
- TicketService - продажа билетов

## Тестирование

```bash
pip install pytest pytest-cov
pytest tests/
pytest tests/ --cov=src --cov-report=html
```

## Модели данных

Основные сущности:
- Tournament - турнир (название, даты, призовой фонд)
- Participant - участник (всадник)
- Horse - лошадь
- Request - заявка на участие
- Race - забег
- RaceResult - результат забега
- Track - трасса
- Judge - судья
- Ticket - билет

Статусы:
- RequestStatus: PENDING -> APPROVED / REJECTED
- TournamentStatus: REGISTRATION -> PREPARATION -> IN_PROGRESS -> COMPLETED

## Конфигурация

Основные параметры (можно изменить в main.py):

- MIN_RIDER_AGE = 16 - Минимальный возраст всадника
- MAX_RIDER_AGE = 100 - Максимальный возраст всадника
- MIN_HORSE_AGE = 1 - Минимальный возраст лошади
- MAX_HORSE_AGE = 40 - Максимальный возраст лошади
- MAX_RATING = 3000 - Максимальный рейтинг
- MIN_TRACK_LENGTH = 100 - Минимальная длина трассы (м)
- MAX_TRACK_LENGTH = 10000 - Максимальная длина трассы (м)
- MAX_PARTICIPANTS_PER_RACE = 20 - Макс. участников в забеге