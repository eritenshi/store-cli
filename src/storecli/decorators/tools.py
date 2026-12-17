"""Модуль декораторов для функций обработки заказов и товаров."""

import functools
from typing import Any, Callable

def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор, логирующий вызовы функции: имя, аргументы и результат."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_str = ", ".join(repr(a) for a in args)
        kwargs_str = ", ".join(f"{k}={v!r}" for k, v in kwargs.items())
        all_args = ", ".join(filter(None, [args_str, kwargs_str]))

        print(f"  [LOG] -> Вызов {func.__name__}({all_args})")
        result = func(*args, **kwargs)
        if isinstance(result, dict) and "name" in result and "total_batch_price" in result:
            print(
                f"  [LOG] <- Возврат из {func.__name__}: "
                f"{result['name']} (итого {result['total_batch_price']:.2f} руб.)"
            )
        else:
            count_info = f"{len(result)} шт." if isinstance(result, list) else repr(result)
            print(f"  [LOG] <- Возврат из {func.__name__}: {count_info}")
        return result

    return wrapper

def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор, считающий количество вызовов через атрибут call_count."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Декоратор с параметром: повторяет вызов функции до times раз при исключении."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    print(
                        f"  [RETRY] Попытка {attempt}/{times} для '{func.__name__}' не удалась: {exc}"
                    )
            assert last_exception is not None
            raise last_exception

        return wrapper

    return decorator
