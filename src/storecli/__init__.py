"""StoreCLI — пакет для обработки каталога товаров и корзины покупок."""

__version__ = "1.0.0"

from .analyzers import ShoppingCart
from .decorators import count_calls, log_calls, retry
from .factories import (
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)
from .pipeline import CheckoutPipeline

__all__ = [
    "ShoppingCart",
    "CheckoutPipeline",
    "create_discount_applier",
    "create_category_filter",
    "create_tax_calculator",
    "create_pipeline",
    "log_calls",
    "count_calls",
    "retry",
    "__version__",
]
git config --global user.name "eritenshi"