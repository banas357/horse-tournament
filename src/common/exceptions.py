class RegistrationError(Exception):
    """Ошибка регистрации"""
    pass


class ValidationError(Exception):
    """Ошибка валидации данных"""
    pass


class NotFoundError(Exception):
    """Объект не найден"""
    pass


class InvalidStatusError(Exception):
    """Неверный статус для операции"""
    pass


class DuplicateError(Exception):
    """Дублирование объекта"""
    pass