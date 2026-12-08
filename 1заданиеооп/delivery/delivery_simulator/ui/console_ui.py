import math

from delivery_simulator.models import DeliveryMethod, DeliverySimulationError, Order, OrderItem
from delivery_simulator.services import OrderService


class ConsoleUI:
    """Консольное меню: ввод данных и вывод результатов, вся логика в OrderService."""

    def __init__(self, order_service: OrderService) -> None:
        self._order_service = order_service
        self._running = False

    def run(self) -> None:
        self._running = True
        print("Добро пожаловать в консольный симулятор службы доставки!")

        while self._running:
            self._print_menu()
            choice = self._read_text("Выберите пункт меню (1–6): ")
            if not self._running:
                break

            if choice == "1":
                self._handle_create_order()
            elif choice == "2":
                self._handle_list_orders()
            elif choice == "3":
                self._handle_select_delivery_method()
            elif choice == "4":
                self._handle_assign_courier()
            elif choice == "5":
                self._handle_change_status()
            elif choice == "6":
                self._handle_exit()
            else:
                print("Ошибка: выберите корректный пункт меню от 1 до 6.")

    @staticmethod
    def _format_order(order: Order) -> str:
        lines = [
            f"=== Заказ #{order.order_number} [{order.status.value}] ===",
            f"Клиент: {order.customer.full_name} (тел.: {order.customer.phone})",
            f"Адрес доставки: {order.delivery_address}",
            "Позиции:",
        ]
        lines.extend(f"  {i}. {item}" for i, item in enumerate(order.items, start=1))

        method = order.delivery_method
        if method is None:
            lines.append("Способ доставки: не выбран")
        else:
            lines.append(f"Способ доставки: {method.name}")
            lines.append(f"Ориентировочный срок: {method.estimate_delivery_time()}")

        if order.courier is not None:
            lines.append(f"Курьер: {order.courier.full_name} ({order.courier.vehicle_type})")
        elif method is not None and not method.requires_courier:
            lines.append("Курьер: не требуется")
        else:
            lines.append("Курьер: не назначен")

        lines.append(f"Сумма товаров: {order.items_subtotal:.2f} ₽")
        lines.append(f"Стоимость доставки: {order.delivery_cost:.2f} ₽")
        lines.append(f"Итого к оплате: {order.total_cost:.2f} ₽")
        return "\n".join(lines)

    @staticmethod
    def _format_method(method: DeliveryMethod, order: Order) -> str:
        courier_note = "требуется курьер" if method.requires_courier else "без курьера"
        return (
            f"{method.name} ({courier_note}) — стоимость: {method.calculate_cost(order):.2f} ₽, "
            f"срок: {method.estimate_delivery_time()}"
        )

    def _print_menu(self) -> None:
        print("\n" + "=" * 50)
        print("МЕНЮ СИМУЛЯТОРА СЛУЖБЫ ДОСТАВКИ")
        print("1. Создать новый заказ и добавить позиции")
        print("2. Показать список существующих заказов")
        print("3. Выбрать способ доставки для заказа")
        print("4. Назначить курьера на заказ")
        print("5. Изменить статус заказа")
        print("6. Завершить работу программы")
        print("=" * 50)

    def _read_text(self, prompt: str, allow_empty: bool = False) -> str:
        while True:
            try:
                value = input(prompt).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nЗавершение работы по сигналу пользователя.")
                self._running = False
                return ""
            if not value and not allow_empty:
                print("Ошибка: значение не может быть пустым. Попробуйте снова.")
                continue
            return value

    def _read_int(self, prompt: str, min_value: int = 1) -> int | None:
        while self._running:
            raw = self._read_text(prompt)
            if not self._running:
                return None
            try:
                number = int(raw)
            except ValueError:
                print("Ошибка: введите целое число.")
                continue
            if number < min_value:
                print(f"Ошибка: число должно быть не меньше {min_value}.")
                continue
            return number
        return None

    def _read_positive_float(self, prompt: str) -> float | None:
        while self._running:
            raw = self._read_text(prompt).replace(",", ".")
            if not self._running:
                return None
            try:
                number = float(raw)
            except ValueError:
                print("Ошибка: введите корректное число (например, 499.50).")
                continue
            if not math.isfinite(number) or number <= 0:
                print("Ошибка: значение должно быть больше нуля.")
                continue
            return number
        return None

    def _prompt_order(self) -> Order | None:
        orders = self._order_service.list_orders()
        if not orders:
            print("Список заказов пока пуст. Сначала создайте заказ (пункт 1).")
            return None

        order_number = self._read_int("Введите номер заказа: ")
        if order_number is None:
            return None
        try:
            return self._order_service.get_order(order_number)
        except DeliverySimulationError as exc:
            print(f"Ошибка: {exc}")
            return None

    def _handle_create_order(self) -> None:
        print("\n--- Создание нового заказа ---")
        customer_name = self._read_text("Имя клиента: ")
        if not self._running:
            return
        customer_phone = self._read_text("Телефон клиента: ")
        if not self._running:
            return
        delivery_address = self._read_text("Адрес доставки: ")
        if not self._running:
            return

        items: list[OrderItem] = []
        while self._running:
            print(f"\nДобавление позиции #{len(items) + 1}:")
            product_name = self._read_text("Название товара: ")
            if not self._running:
                return
            quantity = self._read_int("Количество (шт.): ", min_value=1)
            if quantity is None:
                return
            unit_price = self._read_positive_float("Цена за единицу (₽): ")
            if unit_price is None:
                return

            try:
                item = OrderItem(product_name, quantity, unit_price)
                items.append(item)
                print(f"Добавлено: {item}")
            except DeliverySimulationError as exc:
                print(f"Ошибка: {exc}")
                continue

            more = self._read_text("Добавить ещё одну позицию? (д/н): ").lower()
            if more not in ("д", "да", "y", "yes"):
                break

        if not items:
            print("Заказ не создан: не добавлено ни одной позиции.")
            return

        try:
            order = self._order_service.create_order(
                customer_name=customer_name,
                customer_phone=customer_phone,
                delivery_address=delivery_address,
                items=items,
            )
            print("\nЗаказ успешно создан!")
            print(self._format_order(order))
        except DeliverySimulationError as exc:
            print(f"Не удалось создать заказ: {exc}")

    def _handle_list_orders(self) -> None:
        print("\n--- Список существующих заказов ---")
        orders = self._order_service.list_orders()
        if not orders:
            print("Заказов пока нет.")
            return
        for order in orders:
            print()
            print(self._format_order(order))

    def _handle_select_delivery_method(self) -> None:
        print("\n--- Выбор способа доставки ---")
        order = self._prompt_order()
        if order is None:
            return

        methods = self._order_service.get_delivery_methods()
        print("\nДоступные способы доставки для данного заказа:")
        for idx, method in enumerate(methods, start=1):
            print(f"  {idx}. {self._format_method(method, order)}")

        choice = self._read_int(f"Выберите способ доставки (1–{len(methods)}): ", min_value=1)
        if choice is None:
            return
        if choice > len(methods):
            print(f"Ошибка: выберите вариант от 1 до {len(methods)}.")
            return

        selected_method = methods[choice - 1]
        try:
            updated_order = self._order_service.select_delivery_method(
                order.order_number, selected_method
            )
            print("\nСпособ доставки успешно выбран!")
            print(f"Способ: {selected_method.name}")
            print(f"Рассчитанная стоимость доставки: {updated_order.delivery_cost:.2f} ₽")
            print(f"Ориентировочный срок: {selected_method.estimate_delivery_time()}")
            print(f"Итого по заказу: {updated_order.total_cost:.2f} ₽")
        except DeliverySimulationError as exc:
            print(f"Ошибка: {exc}")

    def _handle_assign_courier(self) -> None:
        print("\n--- Назначение курьера ---")
        order = self._prompt_order()
        if order is None:
            return

        if order.delivery_method is None:
            print("Ошибка: сначала выберите способ доставки для этого заказа (пункт 3).")
            return
        if not order.delivery_method.requires_courier:
            print(
                f"Для выбранного способа доставки «{order.delivery_method.name}» "
                "назначение курьера не требуется."
            )
            return

        available_couriers = self._order_service.list_available_couriers()
        if not available_couriers:
            print("К сожалению, сейчас нет свободных курьеров.")
            return

        print("\nСвободные курьеры:")
        for courier in available_couriers:
            print(f"  {courier}")

        courier_id = self._read_int("Введите ID курьера для назначения: ", min_value=1)
        if courier_id is None:
            return

        try:
            updated_order = self._order_service.assign_courier(order.order_number, courier_id)
            print("\nКурьер успешно назначен!")
            print(self._format_order(updated_order))
        except DeliverySimulationError as exc:
            print(f"Ошибка: {exc}")

    def _handle_change_status(self) -> None:
        print("\n--- Изменение статуса заказа ---")
        order = self._prompt_order()
        if order is None:
            return

        allowed = order.status.allowed_transitions()
        print(f"Текущий статус заказа #{order.order_number}: «{order.status.value}»")
        if not allowed:
            print("Этот заказ находится в конечном статусе, дальнейшие переходы невозможны.")
            return

        print("Доступные статусы для перехода:")
        for idx, status in enumerate(allowed, start=1):
            print(f"  {idx}. {status.value}")

        choice = self._read_int(f"Выберите новый статус (1–{len(allowed)}): ", min_value=1)
        if choice is None:
            return
        if choice > len(allowed):
            print(f"Ошибка: выберите вариант от 1 до {len(allowed)}.")
            return

        target_status = allowed[choice - 1]
        try:
            updated_order = self._order_service.change_order_status(
                order.order_number, target_status
            )
            print("\nСтатус заказа успешно обновлён!")
            print(self._format_order(updated_order))
        except DeliverySimulationError as exc:
            print(f"Ошибка: {exc}")

    def _handle_exit(self) -> None:
        print("Работа симулятора службы доставки завершена. До свидания!")
        self._running = False
