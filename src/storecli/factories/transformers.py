"""Модуль фабрик-замыканий для операций над списком товаров."""

from typing import Callable, Iterable

Operation = Callable[[list[dict]], list[dict]]

def create_discount_applier(percent: float) -> Operation:
    """Фабрика: возвращает функцию, применяющую скидку percent% к цене каждого товара."""
    multiplier = 1 - percent / 100.0

    def apply_discount(items: list[dict]) -> list[dict]:
        return [{**item, "price": round(item["price"] * multiplier, 2)} for item in items]

    return apply_discount

def create_category_filter(category: str) -> Operation:
    """Фабрика фильтрации: возвращает функцию, оставляющую только товары заданной категории."""
    target = category.strip().lower()

    def filter_by_category(items: list[dict]) -> list[dict]:
        return [item.copy() for item in items if item.get("category", "").strip().lower() == target]

    return filter_by_category

def create_tax_calculator(rate: float) -> Operation:
    """Фабрика налогов: возвращает функцию, прибавляющую налог rate (например, 0.2) к цене товара."""
    multiplier = 1 + rate

    def add_tax(items: list[dict]) -> list[dict]:
        return [{**item, "price": round(item["price"] * multiplier, 2)} for item in items]

    return add_tax

def create_pipeline(operations: Iterable[Operation]) -> Operation:
    """Фабрика: возвращает функцию, применяющую список операций последовательно."""
    ops = tuple(operations)

    def run_pipeline(items: list[dict]) -> list[dict]:
        result = items
        for op in ops:
            result = op(result)
        return result

    return run_pipeline
