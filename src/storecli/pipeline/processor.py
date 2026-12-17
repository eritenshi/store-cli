"""Модуль класса-конвейера CheckoutPipeline."""

from typing import Callable, Iterable, Iterator

Operation = Callable[[list[dict]], list[dict]]

class CheckoutPipeline:
    """Класс-конвейер для последовательной обработки товаров с выводом промежуточных шагов."""

    def __init__(self, operations: Iterable[Operation]) -> None:
        """Инициализирует конвейер списком операций."""
        self._operations: list[Operation] = list(operations)

    def process(self, items: list[dict], verbose: bool = True) -> list[dict]:
        """Применяет все операции последовательно и при verbose=True выводит промежуточные шаги."""
        current = items
        for step, operation in enumerate(self._operations, start=1):
            current = operation(current)
            if verbose:
                print(f"Шаг {step} [{operation.__name__}]: {current}")
        return current

    def __len__(self) -> int:
        """Возвращает количество операций в конвейере."""
        return len(self._operations)

    def __iter__(self) -> Iterator[Operation]:
        """Итерация по самим операциям конвейера."""
        return iter(self._operations)
