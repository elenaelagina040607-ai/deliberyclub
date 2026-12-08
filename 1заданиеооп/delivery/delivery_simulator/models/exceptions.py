class DeliverySimulationError(Exception):
    """Базовая ошибка симулятора."""


class ValidationError(DeliverySimulationError, ValueError):
    """Некорректные входные данные."""


class InvalidOrderOperationError(DeliverySimulationError):
    """Операция недопустима в текущем состоянии заказа или курьера."""


class EntityNotFoundError(DeliverySimulationError):
    """Заказ или курьер не найден."""
