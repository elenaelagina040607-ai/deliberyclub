from delivery_simulator.models.delivery_methods import DeliveryMethod
from delivery_simulator.models.entities import Courier, Customer, OrderItem
from delivery_simulator.models.enums import OrderStatus
from delivery_simulator.models.exceptions import InvalidOrderOperationError, ValidationError


class Order:
    def __init__(
        self,
        order_number: int,
        customer: Customer,
        delivery_address: str,
        items: list[OrderItem] | None = None,
    ) -> None:
        if order_number <= 0:
            raise ValidationError("Номер заказа должен быть положительным числом.")
        if not delivery_address.strip():
            raise ValidationError("Адрес доставки не может быть пустым.")

        self._order_number = order_number
        self._customer = customer
        self._delivery_address = delivery_address.strip()
        self._items: list[OrderItem] = []
        self._delivery_method: DeliveryMethod | None = None
        self._courier: Courier | None = None
        self._status = OrderStatus.NEW

        for item in items or []:
            self.add_item(item)

    @property
    def order_number(self) -> int:
        return self._order_number

    @property
    def customer(self) -> Customer:
        return self._customer

    @property
    def delivery_address(self) -> str:
        return self._delivery_address

    @property
    def items(self) -> tuple[OrderItem, ...]:
        return tuple(self._items)

    @property
    def delivery_method(self) -> DeliveryMethod | None:
        return self._delivery_method

    @property
    def courier(self) -> Courier | None:
        return self._courier

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def items_subtotal(self) -> float:
        return round(sum(item.total_price for item in self._items), 2)

    @property
    def delivery_cost(self) -> float:
        if self._delivery_method is None:
            return 0.0
        return round(self._delivery_method.calculate_cost(self), 2)

    @property
    def total_cost(self) -> float:
        return round(self.items_subtotal + self.delivery_cost, 2)

    def add_item(self, item: OrderItem) -> None:
        if self._status != OrderStatus.NEW:
            raise InvalidOrderOperationError(
                f"Нельзя добавлять позиции в заказ #{self._order_number} "
                f"в статусе «{self._status.value}»."
            )
        self._items.append(item)

    def set_delivery_method(self, method: DeliveryMethod) -> None:
        if self._status not in (OrderStatus.NEW, OrderStatus.CONFIRMED):
            raise InvalidOrderOperationError(
                f"Нельзя изменить способ доставки для заказа #{self._order_number} "
                f"в статусе «{self._status.value}»."
            )
        self._delivery_method = method
        # при переходе на способ без курьера ранее назначенный курьер больше не нужен
        if not method.requires_courier and self._courier is not None:
            self._courier.release()
            self._courier = None

    def assign_courier(self, courier: Courier) -> None:
        if self._status in (OrderStatus.DELIVERED, OrderStatus.CANCELLED):
            raise InvalidOrderOperationError(
                f"Нельзя назначить курьера на заказ #{self._order_number} "
                f"в статусе «{self._status.value}»."
            )
        if self._delivery_method is None:
            raise InvalidOrderOperationError(
                "Сначала выберите способ доставки, затем назначайте курьера."
            )
        if not self._delivery_method.requires_courier:
            raise InvalidOrderOperationError(
                f"Способ доставки «{self._delivery_method.name}» не требует назначения курьера."
            )
        if self._courier is courier:
            return

        courier.assign()
        if self._courier is not None:
            self._courier.release()
        self._courier = courier

    def change_status(self, new_status: OrderStatus) -> None:
        allowed = self._status.allowed_transitions()
        if new_status not in allowed:
            allowed_text = ", ".join(s.value for s in allowed) or "нет"
            raise InvalidOrderOperationError(
                f"Недопустимый переход статуса: «{self._status.value}» -> «{new_status.value}». "
                f"Допустимые переходы: {allowed_text}."
            )

        if new_status == OrderStatus.CONFIRMED:
            if not self._items:
                raise InvalidOrderOperationError(
                    "Нельзя подтвердить заказ без единой товарной позиции."
                )
            if self._delivery_method is None:
                raise InvalidOrderOperationError(
                    "Нельзя подтвердить заказ, пока не выбран способ доставки."
                )

        if new_status == OrderStatus.IN_DELIVERY:
            if self._delivery_method.requires_courier and self._courier is None:
                raise InvalidOrderOperationError(
                    "Нельзя передать заказ в доставку без назначенного курьера."
                )

        self._status = new_status
        if new_status in (OrderStatus.DELIVERED, OrderStatus.CANCELLED) and self._courier is not None:
            self._courier.release()
