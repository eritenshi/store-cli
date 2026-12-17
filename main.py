"""Консольная утилита store-cli для обработки каталога товаров и корзины (ЛР № 10)."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from typing import Callable

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from storecli import (
    CheckoutPipeline,
    ShoppingCart,
    __version__,
    count_calls,
    create_category_filter,
    create_discount_applier,
    create_tax_calculator,
    log_calls,
)

LOG_FILE = Path("data") / "app.log"
Operation = Callable[[list[dict]], list[dict]]


class InputFileError(Exception):
    """Ошибка чтения или проверки входного файла (код выхода 1)."""


class OutputFileError(Exception):
    """Ошибка записи выходного файла (код выхода 2)."""


class DataFormatError(Exception):
    """Ошибка формата или структуры JSON-данных (код выхода 3)."""


def write_log(level: str, message: str, log_path: Path = LOG_FILE) -> None:
    """Дописывает строку лога в data/app.log в формате [YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {message}\n"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as file:
            file.write(line)
    except OSError as exc:
        print(f"[WARNING] Не удалось записать лог в {log_path}: {exc}", file=sys.stderr)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="store-cli",
        description="CLI-утилита для фильтрации, расчёта скидок/налогов и анализа корзины товаров.",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=str,
        help="Путь к входному JSON-файлу со списком товаров",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=str(Path("data") / "output.json"),
        type=str,
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы: process (конвейер в файл), analyze (корзина и история), stats (статистика)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод шагов и логирование вызовов операций",
    )
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help="Фильтр товаров по категории (например: Электроника)",
    )
    parser.add_argument(
        "--discount",
        type=float,
        default=None,
        help="Размер скидки в процентах (например: 10)",
    )
    parser.add_argument(
        "--tax",
        type=float,
        default=None,
        help="Ставка налога в долях (например: 0.20 для 20%%)",
    )
    return parser.parse_args(argv)


def load_data(input_path: Path) -> list[dict]:
    """Загружает и валидирует JSON-список товаров из файла."""
    if not input_path.exists():
        raise InputFileError(f"Входной файл не найден: {input_path}")
    if input_path.is_dir():
        raise InputFileError(f"Указанный путь является папкой, а не файлом: {input_path}")

    try:
        raw_text = input_path.read_text(encoding="utf-8")
    except PermissionError as exc:
        raise InputFileError(f"Нет прав на чтение файла: {input_path}") from exc
    except OSError as exc:
        raise InputFileError(f"Ошибка чтения файла {input_path}: {exc}") from exc

    if not raw_text.strip():
        msg = f"Входной файл пуст: {input_path}. Работа продолжается с пустым списком."
        print(f"[WARNING] {msg}")
        write_log("WARNING", msg)
        return []

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise DataFormatError(f"Битый JSON в файле {input_path}: {exc}") from exc

    if not isinstance(parsed, list) or not all(isinstance(item, dict) for item in parsed):
        raise DataFormatError(
            f"Неверная структура данных в {input_path}: ожидается JSON-массив объектов (товаров)."
        )

    for idx, item in enumerate(parsed):
        if "name" not in item or "price" not in item or not isinstance(item["price"], (int, float)):
            raise DataFormatError(
                f"Некорректная запись товара №{idx + 1} в {input_path}: обязательны поля 'name' и числовой 'price'."
            )

    write_log("INFO", f"Загружен файл: {input_path} ({len(raw_text)} символов, {len(parsed)} записей)")
    return parsed


def save_data(output_path: Path, data: list[dict]) -> None:
    """Сохраняет обработанный список товаров в выходной JSON-файл."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        serialized = json.dumps(data, ensure_ascii=False, indent=2)
        output_path.write_text(serialized + "\n", encoding="utf-8")
    except PermissionError as exc:
        raise OutputFileError(f"Нет прав на запись в файл: {output_path}") from exc
    except OSError as exc:
        raise OutputFileError(f"Ошибка записи файла {output_path}: {exc}") from exc

    write_log("INFO", f"Результат сохранён в файл: {output_path} ({len(data)} записей)")


def build_operations(args: argparse.Namespace) -> list[Operation]:
    """Собирает список операций из фабрик ЛР № 8 на основе аргументов CLI."""
    operations: list[Operation] = []

    if args.category is not None:
        operations.append(create_category_filter(args.category))
    if args.discount is not None:
        operations.append(create_discount_applier(args.discount))
    if args.tax is not None:
        operations.append(create_tax_calculator(args.tax))

    if args.verbose:
        operations = [count_calls(log_calls(op)) for op in operations]

    return operations


def mode_process(data: list[dict], args: argparse.Namespace, output_path: Path) -> None:
    """Режим process: прогоняет данные через CheckoutPipeline и сохраняет результат в файл."""
    operations = build_operations(args)
    if not operations:
        msg = "Фильтры и преобразования не заданы — возвращаю исходные данные без изменений."
        print(f"[WARNING] {msg}")
        write_log("WARNING", msg)
        save_data(output_path, data)
        print(f"Сохранено {len(data)} записей в {output_path}")
        return

    pipeline = CheckoutPipeline(operations)
    current = data
    for op in pipeline:
        current = op(current)
        if args.verbose:
            print(f"Шаг [{op.__name__}]: {current}")
        write_log("INFO", f"Применён фильтр/операция '{op.__name__}': осталось {len(current)} записей")

    save_data(output_path, current)
    print(f"Обработка завершена: {len(current)} записей сохранено в {output_path}")


def mode_analyze(data: list[dict], args: argparse.Namespace) -> None:
    """Режим analyze: применяет операции через ShoppingCart и выводит историю и размер."""
    operations = build_operations(args)
    cart = ShoppingCart(data)

    if not operations:
        msg = "Операции не заданы — корзина оставлена в исходном состоянии."
        print(f"[WARNING] {msg}")
        write_log("WARNING", msg)
    else:
        for op in operations:
            cart(op)
            write_log("INFO", f"Операция '{op.__name__}' применена к корзине: {len(cart)} записей")

    print(str(cart))
    print(f"Количество товаров в корзине: {len(cart)}")
    print(f"История операций: {cart.history()}")


def mode_stats(data: list[dict]) -> None:
    """Режим stats: выводит сводную статистику по каталогу товаров."""
    cart = ShoppingCart(data)
    items = cart.items
    total_count = len(cart)

    if total_count == 0:
        print("Каталог пуст: невозможно рассчитать ценовую статистику.")
        write_log("INFO", "Выведена статистика для пустого набора данных (0 записей)")
        return

    prices = [float(item["price"]) for item in items]
    categories = sorted({str(item.get("category", "Без категории")) for item in items})
    total_sum = round(sum(prices), 2)
    avg_price = round(total_sum / total_count, 2)
    min_price = min(prices)
    max_price = max(prices)

    print(f"Всего товаров:        {total_count}")
    print(f"Общая стоимость:      {total_sum:.2f} руб.")
    print(f"Средняя цена:         {avg_price:.2f} руб.")
    print(f"Диапазон цен:         {min_price:.2f} – {max_price:.2f} руб.")
    print(f"Уникальные категории: {', '.join(categories)} ({len(categories)} шт.)")

    write_log(
        "INFO",
        f"Рассчитана статистика: товаров={total_count}, сумма={total_sum:.2f}, категорий={len(categories)}",
    )


def main(argv: list[str] | None = None) -> int:
    """Главная точка входа CLI-утилиты."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск store-cli v{__version__}")
    write_log("INFO", f"Аргументы запуска: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        data = load_data(input_path)
        if args.mode == "process":
            mode_process(data, args, output_path)
        elif args.mode == "analyze":
            mode_analyze(data, args)
        elif args.mode == "stats":
            mode_stats(data)
    except InputFileError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except OutputFileError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 2
    except DataFormatError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 3

    write_log("INFO", "Работа утилиты успешно завершена (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
