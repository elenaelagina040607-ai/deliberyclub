from enum import Enum


class OrderStatus(Enum):
    NEW = "Новый"
    CONFIRMED = "Подтверждён"
    IN_DELIVERY = "В доставке"
    DELIVERED = "Доставлен"
    CANCELLED = "Отменён"

    def allowed_transitions(self) -> tuple["OrderStatus", ...]:
        return _TRANSITIONS[self]


_TRANSITIONS = {
    OrderStatus.NEW: (OrderStatus.CONFIRMED, OrderStatus.CANCELLED),
    OrderStatus.CONFIRMED: (OrderStatus.IN_DELIVERY, OrderStatus.CANCELLED),
    OrderStatus.IN_DELIVERY: (OrderStatus.DELIVERED, OrderStatus.CANCELLED),
    OrderStatus.DELIVERED: (),
    OrderStatus.CANCELLED: (),
}
