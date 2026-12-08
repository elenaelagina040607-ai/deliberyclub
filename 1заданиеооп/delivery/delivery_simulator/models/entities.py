import math

from delivery_simulator.models.exceptions import InvalidOrderOperationError, ValidationError


def _require_text(value: str, field_name: str) -> str:
    value = value.strip()
    if not value:
        raise ValidationError(f"Поле «{field_name}» не может быть пустым.")
    return value


class Customer:
    def __init__(self, customer_id: int, full_name: str, phone: str) -> None:
        if customer_id <= 0:
            raise ValidationError("Идентификатор клиента должен быть положительным числом.")
        self._customer_id = customer_id
        self._full_name = _require_text(full_name, "Имя клиента")
        self._phone = _require_text(phone, "Телефон клиента")

    @property
    def full_name(self) -> str:
        return self._full_name

    @property
    def phone(self) -> str:
        return self._phone


class Courier:
    def __init__(self, courier_id: int, full_name: str, phone: str, vehicle_type: str) -> None:
        if courier_id <= 0:
            raise ValidationError("Идентификатор курьера должен быть положительным числом.")
        self._courier_id = courier_id
        self._full_name = _require_text(full_name, "Имя курьера")
        self._phone = _require_text(phone, "Телефон курьера")
        self._vehicle_type = _require_text(vehicle_type, "Транспорт курьера")
        self._is_available = True

    @property
    def full_name(self) -> str:
        return self._full_name

    @property
    def vehicle_type(self) -> str:
        return self._vehicle_type

    @property
    def is_available(self) -> bool:
        return self._is_available

    def assign(self) -> None:
        if not self._is_available:
            raise InvalidOrderOperationError(
                f"Курьер {self._full_name} сейчас занят и не может быть назначен."
            )
        self._is_available = False

    def release(self) -> None:
        self._is_available = True

    def __str__(self) -> str:
        status = "свободен" if self._is_available else "занят"
        return f"#{self._courier_id} {self._full_name} ({self._vehicle_type}, {status})"


class OrderItem:
    def __init__(self, product_name: str, quantity: int, unit_price: float) -> None:
        self._product_name = _require_text(product_name, "Название товара")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValidationError("Количество товара должно быть целым положительным числом.")
        price = round(float(unit_price), 2)
        if not math.isfinite(price) or price <= 0:
            raise ValidationError("Цена товара должна быть не меньше 0.01 ₽.")
        self._quantity = quantity
        self._unit_price = price

    @property
    def product_name(self) -> str:
        return self._product_name

    @property
    def quantity(self) -> int:
        return self._quantity

    @property
    def unit_price(self) -> float:
        return self._unit_price

    @property
    def total_price(self) -> float:
        return round(self._quantity * self._unit_price, 2)

    def __str__(self) -> str:
        return (
            f"{self._product_name} × {self._quantity} шт. "
            f"по {self._unit_price:.2f} ₽ = {self.total_price:.2f} ₽"
        )
