import sys

from delivery_simulator.services import OrderService
from delivery_simulator.ui import ConsoleUI


def main() -> None:
    # символ ₽ и русский текст не выводятся в консолях с кодировкой cp1251/cp866
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    ConsoleUI(OrderService()).run()


if __name__ == "__main__":
    main()
