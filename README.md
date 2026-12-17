# store-cli

Консольная утилита для фильтрации каталога товаров, расчёта скидок и налогов, а также анализа корзины покупок на базе модульного пакета `storecli`.

## Вариант и предметная область

* **Вариант ЛР № 8:** `Closure_6` (студенты № 6 / № 12)
* **Предметная область:** Товары / корзина интернет-магазина (`list[dict]`)
* **Обоснование формата входных данных:** Выбран формат `.json`, так как каждый товар представляет собой структурированную запись с несколькими разнотипными полями (`name`, `category`, `price`).

## Структура проекта

    store-cli/
    ├── README.md
    ├── LICENSE
    ├── requirements.txt
    ├── .gitignore
    ├── main.py
    ├── data/
    │   ├── input.json
    │   ├── output.json        # игнорируется Git
    │   └── app.log            # игнорируется Git
    ├── src/
    │   └── storecli/
    │       ├── __init__.py
    │       ├── factories/
    │       │   ├── __init__.py
    │       │   └── transformers.py
    │       ├── decorators/
    │       │   ├── __init__.py
    │       │   └── tools.py
    │       ├── analyzers/
    │       │   ├── __init__.py
    │       │   └── analyzer.py
    │       └── pipeline/
    │           ├── __init__.py
    │           └── processor.py
    ├── tests/
    │   ├── __init__.py
    │   ├── test_factories.py
    │   ├── test_decorators.py
    │   ├── test_analyzers.py
    │   └── test_pipeline.py
    └── examples/
        └── demo_usage.sh

## Установка и требования

* Требуется **Python 3.10+**.
* Внешние библиотеки не используются (только стандартная библиотека Python).
* Клонирование репозитория:

    git clone https://github.com/eritenshi/store-cli.git
    cd store-cli

## Примеры запуска

1. Просмотр справки по всем аргументам:

    python main.py --help

2. Обработка каталога в режиме конвейера (`process`) с фильтрацией по категории, скидкой 10%, налогом 20% и подробным выводом (`-v`):

    python main.py -i data/input.json -o data/output.json --mode process --category "Электроника" --discount 10 --tax 0.20 -v

3. Анализ корзины (`analyze`) с просмотром истории применённых операций:

    python main.py -i data/input.json --mode analyze --category "Электроника" --discount 15

4. Вывод сводной статистики по каталогу (`stats` — количество позиций, общая стоимость, средняя цена, диапазон цен и уникальные категории):

    python main.py -i data/input.json --mode stats

## Формат входного файла

Входной файл `data/input.json` содержит JSON-массив объектов товаров:

    [
      {"name": "Компьютер", "category": "Электроника", "price": 90000},
      {"name": "Мышка", "category": "Электроника", "price": 3000},
      {"name": "Кофемашина", "category": "Техника", "price": 25000}
    ]

## Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--input` | `-i` | `str` | Да | — | Путь к входному JSON-файлу |
| `--output` | `-o` | `str` | Нет | `data/output.json` | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` | Нет | `process` | Режим работы (`process`, `analyze`, `stats`) |
| `--verbose` | `-v` | флаг | Нет | `False` | Подробный вывод шагов и декораторов |
| `--category` | — | `str` | Нет | `None` | Фильтрация товаров по категории |
| `--discount` | — | `float` | Нет | `None` | Скидка на товары в процентах |
| `--tax` | — | `float` | Нет | `None` | Налоговая ставка в долях (например, `0.20`) |
| `--help` | `-h` | — | Нет | — | Вывод справки по использованию |

## Запуск модульных тестов

    python -m unittest discover tests -v

## Автор и репозиторий

* **Автор:** Исламова Вероника Валерьевна, группа ИТ-7
* **GitHub:** https://github.com/eritenshi/store-cli

## Команды для демонстрации и проверки на защите

### 1. Вывод архитектуры (структуры) проекта в терминале PowerShell

    Get-ChildItem -Recurse -Name | Where-Object { $_ -notmatch '(\.venv|\.git|__pycache__|\.idea)' }

### 2. Справка CLI и запуск модульных тестов

    python main.py --help
    python -m unittest discover tests -v

### 3. Запуск всех режимов работы (`process`, `analyze`, `stats`)

    python main.py -i data/input.json -o data/output.json --mode process --category "Электроника" --discount 10 --tax 0.20 -v
    python main.py -i data/input.json --mode analyze --category "Электроника" --discount 10
    python main.py -i data/input.json --mode stats

### 4. Проверка негативных сценариев (коды выхода 1, 0, 3, 2) и журнала `app.log`

    python main.py -i missing.json; echo "Код выхода: $LASTEXITCODE"
    python main.py -i data/; echo "Код выхода: $LASTEXITCODE"
    "" | Out-File -Encoding utf8 data/empty.json; python main.py -i data/empty.json; echo "Код выхода: $LASTEXITCODE"
    "{ broken" | Out-File -Encoding utf8 data/broken.json; python main.py -i data/broken.json; echo "Код выхода: $LASTEXITCODE"
    "[]" | Out-File -Encoding utf8 data/readonly.json; attrib +R data/readonly.json; python main.py -i data/input.json -o data/readonly.json; echo "Код выхода: $LASTEXITCODE"
    attrib -R data/readonly.json; Remove-Item data/empty.json, data/broken.json, data/readonly.json
    Get-Content data/app.log -Tail 15 -Encoding UTF8

