# tests/test_utils.py
import pytest
from storage_pkg.utils import PositiveFloat, validate_args

# Простой класс для тестирования дескриптора
class Dummy:
    val = PositiveFloat("val", default=1.0)

# Проверяем работу дескриптора PositiveFloat
def test_positive_float_descriptor_set_get():
    d = Dummy()
    # значение по умолчанию — 1.0
    assert d.val == 1.0
    # можно установить положительное значение
    d.val = 5.5
    assert d.val == 5.5
    # при попытке установить отрицательное значение — ошибка
    with pytest.raises(ValueError):
        d.val = -3

# Проверяем работу декоратора validate_args
def test_validate_args_decorator():
    from storage_pkg.models import HDD
    h = HDD()
    # корректный аргумент (положительный) работает
    assert h.read_time_seconds(1) > 0
    # отрицательный объём должен вызвать исключение
    with pytest.raises(ValueError):
        h.write_time_seconds(-1)

