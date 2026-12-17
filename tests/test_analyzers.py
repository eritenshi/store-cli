"""Тесты для класса-анализатора ShoppingCart."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from storecli.analyzers import ShoppingCart
from storecli.factories import create_category_filter, create_discount_applier

class TestShoppingCart(unittest.TestCase):
    """Проверка методов ShoppingCart (__call__, __len__, __str__, history)."""

    def test_cart_operations_and_history(self) -> None:
        products = [
            {"name": "Компьютер", "category": "Электроника", "price": 90000},
            {"name": "Кофемашина", "category": "Техника", "price": 25000},
        ]
        cart = ShoppingCart(products)
        self.assertEqual(len(cart), 2)

        cart(create_category_filter("Электроника"))(create_discount_applier(10))
        self.assertEqual(len(cart), 1)
        self.assertEqual(cart.history(), ["filter_by_category", "apply_discount"])
        self.assertIn("Компьютер", str(cart))

    def test_empty_cart_str(self) -> None:
        cart = ShoppingCart([])
        self.assertEqual(str(cart), "Корзина пуста")

if __name__ == "__main__":
    unittest.main()
