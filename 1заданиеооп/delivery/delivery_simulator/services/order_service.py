from delivery_simulator.models import (
    Courier,
    Customer,
    DeliveryMethod,
    EntityNotFoundError,
    ExpressDelivery,
    Order,
    OrderItem,
    OrderStatus,
    PickupDelivery,
    StandardDelivery,
    ValidationError,
)


class OrderService:
    """Хранит заказы и курьеров в памяти и выполняет операции над ними."""

    def __init__(self) -> None:
        self._orders: dict[int, Order] = {}
        self._next_order_number = 1
        self._next_customer_id = 1
        self._delivery_methods: list[DeliveryMethod] = [
            StandardDelivery(),
            ExpressDelivery(),
            PickupDelivery(),
        ]
        self._couriers: dict[int, Courier] = {
            1: Courier(1, "Алексей Смирнов", "+7 (900) 111-22-33", "Автомобиль"),
            2: Courier(2, "Мария Иванова", "+7 (900) 222-33-44", "Велосипед"),
            3: Courier(3, "Дмитрий Кузнецов", "+7 (900) 333-44-55", "Пеший"),
        }

    def create_order(
        self,
        customer_name: str,
        customer_phone: str,
        delivery_address: str,
        items: list[OrderItem],
    ) -> Order:
        if not items:
            raise ValidationError("Заказ должен содержать хотя бы одну товарную позицию.")

        customer = Customer(self._next_customer_id, customer_name, customer_phone)
        order = Order(self._next_order_number, customer, delivery_address, items)
        self._orders[order.order_number] = order
        self._next_customer_id += 1
        self._next_order_number += 1
        return order

    def get_order(self, order_number: int) -> Order:
        order = self._orders.get(order_number)
        if order is None:
            raise EntityNotFoundError(f"Заказ #{order_number} не найден.")
        return order

    def list_orders(self) -> list[Order]:
        return [self._orders[number] for number in sorted(self._orders)]

    def get_delivery_methods(self) -> list[DeliveryMethod]:
        return list(self._delivery_methods)

    def select_delivery_method(self, order_number: int, method: DeliveryMethod) -> Order:
        order = self.get_order(order_number)
        order.set_delivery_method(method)
        return order

    def list_available_couriers(self) -> list[Courier]:
        return [c for _, c in sorted(self._couriers.items()) if c.is_available]

    def assign_courier(self, order_number: int, courier_id: int) -> Order:
        order = self.get_order(order_number)
        courier = self._couriers.get(courier_id)
        if courier is None:
            raise EntityNotFoundError(f"Курьер #{courier_id} не найден.")
        order.assign_courier(courier)
        return order

    def change_order_status(self, order_number: int, new_status: OrderStatus) -> Order:
        order = self.get_order(order_number)
        order.change_status(new_status)
        return order
