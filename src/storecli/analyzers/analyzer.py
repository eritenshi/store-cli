"""Модуль класса-анализатора ShoppingCart."""

from typing import Callable

Operation = Callable[[list[dict]], list[dict]]

class ShoppingCart:
    """Класс-корзина покупок, поддерживающий применение операций через вызов объекта."""

    def __init__(self, items: list[dict]) -> None:
        """Инициализирует корзину копией списка товаров и пустой историей операций."""
        self._items: list[dict] = [item.copy() for item in items]
        self._history: list[str] = []

    def __call__(self, operation: Operation) -> "ShoppingCart":
        """Применяет операцию к товарам, мутирует корзину и записывает имя операции в историю."""
        self._items = operation(self._items)
        self._history.append(operation.__name__)
        return self

    def __len__(self) -> int:
        """Возвращает количество товаров в корзине."""
        return len(self._items)

    def __str__(self) -> str:
        """Красивое представление корзины (первые 3 товара)."""
        if not self._items:
            return "Корзина пуста"
        preview = ", ".join(f"{item['name']} ({item['price']} руб.)" for item in self._items[:3])
        extra = f" ... и ещё {len(self._items) - 3}" if len(self._items) > 3 else ""
        return f"Корзина [{len(self)} шт.]: {preview}{extra}"

    def history(self) -> list[str]:
        """Возвращает список имён применённых операций."""
        return list(self._history)

    @property
    def items(self) -> list[dict]:
        """Возвращает копию текущего списка товаров в корзине."""
        return [item.copy() for item in self._items]
