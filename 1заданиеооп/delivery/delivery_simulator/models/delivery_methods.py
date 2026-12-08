from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from delivery_simulator.models.order import Order


class DeliveryMethod(ABC):
    """Способ доставки: стоимость и срок зависят от конкретного класса."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def requires_courier(self) -> bool: ...

    @abstractmethod
    def calculate_cost(self, order: "Order") -> float: ...

    @abstractmethod
    def estimate_delivery_time(self) -> str: ...


class StandardDelivery(DeliveryMethod):
    """300 ₽, бесплатно при сумме товаров от 3000 ₽."""

    BASE_COST = 300.0
    FREE_THRESHOLD = 3000.0

    @property
    def name(self) -> str:
        return "Стандартная доставка курьером"

    @property
    def requires_courier(self) -> bool:
        return True

    def calculate_cost(self, order: "Order") -> float:
        if order.items_subtotal >= self.FREE_THRESHOLD:
            return 0.0
        return self.BASE_COST

    def estimate_delivery_time(self) -> str:
        return "2–3 рабочих дня"


class ExpressDelivery(DeliveryMethod):
    """600 ₽ плюс 5% от суммы товаров."""

    BASE_COST = 600.0
    SURCHARGE_RATE = 0.05

    @property
    def name(self) -> str:
        return "Экспресс-доставка"

    @property
    def requires_courier(self) -> bool:
        return True

    def calculate_cost(self, order: "Order") -> float:
        return round(self.BASE_COST + order.items_subtotal * self.SURCHARGE_RATE, 2)

    def estimate_delivery_time(self) -> str:
        return "В течение 2–4 часов (день в день)"


class PickupDelivery(DeliveryMethod):
    """Самовывоз из пункта выдачи, бесплатно и без курьера."""

    DEFAULT_POINT = "Центральный ПВЗ, ул. Ленина, д. 10"

    def __init__(self, pickup_point: str = DEFAULT_POINT) -> None:
        self._pickup_point = pickup_point.strip() or self.DEFAULT_POINT

    @property
    def name(self) -> str:
        return f"Самовывоз ({self._pickup_point})"

    @property
    def requires_courier(self) -> bool:
        return False

    def calculate_cost(self, order: "Order") -> float:
        return 0.0

    def estimate_delivery_time(self) -> str:
        return "Готов к выдаче в течение 1 часа"
