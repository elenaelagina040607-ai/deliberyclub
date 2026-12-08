import unittest

from delivery_simulator.models import (
    Courier,
    Customer,
    EntityNotFoundError,
    ExpressDelivery,
    InvalidOrderOperationError,
    Order,
    OrderItem,
    OrderStatus,
    PickupDelivery,
    StandardDelivery,
    ValidationError,
)
from delivery_simulator.services import OrderService


class TestEntitiesValidation(unittest.TestCase):
    def test_customer_validation(self) -> None:
        with self.assertRaises(ValidationError):
            Customer(0, "Иван", "+79001234567")
        with self.assertRaises(ValidationError):
            Customer(1, "   ", "+79001234567")
        with self.assertRaises(ValidationError):
            Customer(1, "Иван", "")

    def test_order_item_validation_and_total(self) -> None:
        item = OrderItem("Наушники", 2, 1500.5)
        self.assertEqual(item.total_price, 3001.0)
        with self.assertRaises(ValidationError):
            OrderItem("", 1, 100.0)
        with self.assertRaises(ValidationError):
            OrderItem("Книга", 0, 100.0)
        with self.assertRaises(ValidationError):
            OrderItem("Книга", 1, -50.0)
        with self.assertRaises(ValidationError):
            OrderItem("Книга", 1, float("nan"))
        with self.assertRaises(ValidationError):
            OrderItem("Книга", 1, 0.001)
        with self.assertRaises(ValidationError):
            OrderItem("Книга", True, 100.0)

    def test_courier_assign_and_release(self) -> None:
        courier = Courier(1, "Алексей", "+79001112233", "Авто")
        self.assertTrue(courier.is_available)
        courier.assign()
        self.assertFalse(courier.is_available)
        with self.assertRaises(InvalidOrderOperationError):
            courier.assign()
        courier.release()
        self.assertTrue(courier.is_available)


class TestDeliveryMethods(unittest.TestCase):
    def setUp(self) -> None:
        self.customer = Customer(1, "Анна Петрова", "+79005556677")

    def test_standard_delivery_cost_and_threshold(self) -> None:
        order_small = Order(1, self.customer, "ул. Мира, 1", [OrderItem("Кружка", 1, 500.0)])
        standard = StandardDelivery()
        order_small.set_delivery_method(standard)
        self.assertEqual(order_small.delivery_cost, 300.0)
        self.assertEqual(order_small.total_cost, 800.0)

        order_large = Order(2, self.customer, "ул. Мира, 1", [OrderItem("Монитор", 1, 3500.0)])
        order_large.set_delivery_method(standard)
        self.assertEqual(order_large.delivery_cost, 0.0)
        self.assertEqual(order_large.total_cost, 3500.0)

    def test_express_delivery_cost(self) -> None:
        order = Order(1, self.customer, "ул. Мира, 1", [OrderItem("Клавиатура", 1, 2000.0)])
        express = ExpressDelivery()
        order.set_delivery_method(express)
        self.assertEqual(order.delivery_cost, 700.0)  # 600 + 5% от 2000
        self.assertTrue(express.requires_courier)

    def test_pickup_delivery_requires_no_courier(self) -> None:
        order = Order(1, self.customer, "ул. Мира, 1", [OrderItem("Мышь", 1, 1000.0)])
        pickup = PickupDelivery()
        order.set_delivery_method(pickup)
        self.assertEqual(order.delivery_cost, 0.0)
        self.assertFalse(pickup.requires_courier)

        courier = Courier(1, "Алексей", "+79001112233", "Авто")
        with self.assertRaises(InvalidOrderOperationError):
            order.assign_courier(courier)
        self.assertTrue(courier.is_available)


class TestOrderLifecycleAndService(unittest.TestCase):
    def test_full_order_lifecycle_with_courier(self) -> None:
        service = OrderService()
        order = service.create_order(
            "Иван Сидоров",
            "+79009998877",
            "пр. Победы, д. 5",
            [OrderItem("Смартфон", 1, 10000.0)],
        )
        self.assertEqual(order.status, OrderStatus.NEW)

        # Нельзя подтвердить без способа доставки
        with self.assertRaises(InvalidOrderOperationError):
            service.change_order_status(order.order_number, OrderStatus.CONFIRMED)

        service.select_delivery_method(order.order_number, ExpressDelivery())
        service.change_order_status(order.order_number, OrderStatus.CONFIRMED)
        self.assertEqual(order.status, OrderStatus.CONFIRMED)

        # Нельзя добавить позицию после подтверждения
        with self.assertRaises(InvalidOrderOperationError):
            order.add_item(OrderItem("Чехол", 1, 500.0))

        # Нельзя передать в доставку без курьера
        with self.assertRaises(InvalidOrderOperationError):
            service.change_order_status(order.order_number, OrderStatus.IN_DELIVERY)

        service.assign_courier(order.order_number, 1)
        self.assertFalse(order.courier.is_available)

        service.change_order_status(order.order_number, OrderStatus.IN_DELIVERY)
        self.assertEqual(order.status, OrderStatus.IN_DELIVERY)

        service.change_order_status(order.order_number, OrderStatus.DELIVERED)
        self.assertEqual(order.status, OrderStatus.DELIVERED)
        # После доставки курьер освобождается
        self.assertTrue(order.courier.is_available)

        # Из конечного статуса нельзя перейти дальше
        with self.assertRaises(InvalidOrderOperationError):
            service.change_order_status(order.order_number, OrderStatus.CANCELLED)

    def test_pickup_order_can_be_delivered_without_courier(self) -> None:
        service = OrderService()
        order = service.create_order(
            "Ольга",
            "+79001231234",
            "Самовывоз",
            [OrderItem("Книга", 2, 400.0)],
        )
        service.select_delivery_method(order.order_number, PickupDelivery())
        service.change_order_status(order.order_number, OrderStatus.CONFIRMED)
        service.change_order_status(order.order_number, OrderStatus.IN_DELIVERY)
        service.change_order_status(order.order_number, OrderStatus.DELIVERED)
        self.assertEqual(order.status, OrderStatus.DELIVERED)

    def test_not_found_errors(self) -> None:
        service = OrderService()
        with self.assertRaises(EntityNotFoundError):
            service.get_order(999)


if __name__ == "__main__":
    unittest.main()
