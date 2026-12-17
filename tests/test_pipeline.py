"""Тесты для класса-конвейера CheckoutPipeline."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from storecli.factories import create_category_filter, create_discount_applier, create_tax_calculator
from storecli.pipeline import CheckoutPipeline

class TestCheckoutPipeline(unittest.TestCase):
    """Проверка CheckoutPipeline (process, __len__, __iter__)."""

    def test_pipeline_len_iter_and_process(self) -> None:
        products = [
            {"name": "Компьютер", "category": "Электроника", "price": 90000},
            {"name": "Кофемашина", "category": "Техника", "price": 25000},
        ]
        pipeline = CheckoutPipeline([
            create_category_filter("Электроника"),
            create_discount_applier(10),
            create_tax_calculator(0.20),
        ])
        self.assertEqual(len(pipeline), 3)
        self.assertEqual(
            [op.__name__ for op in pipeline],
            ["filter_by_category", "apply_discount", "add_tax"],
        )

        result = pipeline.process(products, verbose=False)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["price"], 97200.0)

    def test_pipeline_empty_operations(self) -> None:
        products = [{"name": "Мышка", "category": "Электроника", "price": 3000}]
        pipeline = CheckoutPipeline([])
        self.assertEqual(pipeline.process(products, verbose=False), products)

if __name__ == "__main__":
    unittest.main()
