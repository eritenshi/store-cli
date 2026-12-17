"""Тесты для фабрик-замыканий из пакета storecli.factories."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from storecli.factories import (
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)

class TestFactories(unittest.TestCase):
    """Проверка фабрик фильтрации, скидок, налогов и конвейера."""

    def setUp(self) -> None:
        self.items = [
            {"name": "Компьютер", "category": "Электроника", "price": 90000},
            {"name": "Кофемашина", "category": "Техника", "price": 25000},
        ]

    def test_category_filter(self) -> None:
        flt = create_category_filter("Электроника")
        res = flt(self.items)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["name"], "Компьютер")

    def test_discount_and_tax(self) -> None:
        pipeline = create_pipeline([create_discount_applier(10), create_tax_calculator(0.20)])
        res = pipeline([{"name": "Мышка", "category": "Электроника", "price": 1000}])
        self.assertEqual(res[0]["price"], 1080.0)

    def test_empty_input(self) -> None:
        self.assertEqual(create_category_filter("Электроника")([]), [])

if __name__ == "__main__":
    unittest.main()
