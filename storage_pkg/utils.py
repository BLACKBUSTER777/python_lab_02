# storage_pkg/utils.py
from typing import Any, Callable
import functools
import time


class PositiveFloat:
    """
    Простой дескриптор, который гарантирует положительное float значение.
    Используется совместно с явным присвоением в __post_init__ или через свойства.
    """
    def __init__(self, name: str, default: float = 0.0):
        self.name = "_" + name
        self.default = float(default)

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.name, self.default)

    def __set__(self, instance, value):
        if value is None:
            raise ValueError(f"{self.name} cannot be None")
        try:
            val = float(value)
        except Exception:
            raise ValueError(f"{self.name} must be a number")
        if val <= 0:
            raise ValueError(f"{self.name} must be > 0")
        setattr(instance, self.name, val)


def log_call(fn: Callable) -> Callable:
    """
    Декоратор, логирующий вызов функции (на stdout). Не мешает возвращаемому значению.
    """
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        t0 = time.time()
        print(f"[log_call] Calling {fn.__name__} with args={args[1:] if len(args)>1 else args} kwargs={kwargs}")
        result = fn(*args, **kwargs)
        t1 = time.time()
        print(f"[log_call] {fn.__name__} returned in {t1 - t0:.4f}s")
        return result
    return wrapper


def validate_args(fn: Callable) -> Callable:
    """
    Декоратор, проверяющий что все позиционные числовые аргументы (после self) > 0.
    Применим для методов read_time_seconds/write_time_seconds.
    """
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        # skip self (args[0]) if method
        positional = args[1:] if len(args) and hasattr(args[0], '__class__') else args
        for a in positional:
            if isinstance(a, (int, float)) and a <= 0:
                raise ValueError("Numeric arguments must be > 0")
        for v in kwargs.values():
            if isinstance(v, (int, float)) and v <= 0:
                raise ValueError("Numeric arguments must be > 0")
        return fn(*args, **kwargs)
    return wrapper
