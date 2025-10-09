# tests/test_models.py
import pytest
from storage_pkg.models import HDD, SSD, Flash, StorageDevice

# Проверяем, что все устройства правильно наследуются от базового класса
def test_inheritance_and_types():
    h = HDD()
    s = SSD()
    f = Flash()
    # все устройства должны быть наследниками StorageDevice
    assert isinstance(h, StorageDevice)
    assert isinstance(s, StorageDevice)
    assert isinstance(f, StorageDevice)
    # проверка имён классов
    assert h.__class__.__name__ == "HDD"
    assert s.__class__.__name__ == "SSD"
    assert f.__class__.__name__ == "Flash"

# Проверяем расчёт стоимости за 1 ГБ памяти
def test_area_volume_not_used_but_prices_are_ok():
    # создаём HDD с ценой 100 и ёмкостью 2000 ГБ
    h = HDD(price=100, capacity_gb=2000)
    # ожидаем, что цена за ГБ = 100 / 2000 = 0.05
    assert pytest.approx(h.price_per_gb(), rel=1e-6) == 0.05

# Проверяем корректность расчёта времени чтения/записи
def test_read_write_times_are_positive():
    # создаём SSD с известными скоростями
    ssd = SSD(read_speed_mb_s=3500, write_speed_mb_s=3000)
    # читаем и записываем 10 ГБ
    read_t = ssd.read_time_seconds(10)
    write_t = ssd.write_time_seconds(10)
    # время всегда должно быть положительным
    assert read_t > 0
    assert write_t > 0
    # чтение обычно быстрее записи
    assert read_t < write_t * 2

# Проверяем, что при отрицательном объёме данных возникает ошибка
def test_exceptions_for_negative_values():
    ssd = SSD()
    # отрицательный или нулевой объём — ошибка
    with pytest.raises(ValueError):
        ssd.read_time_seconds(-5)
    with pytest.raises(ValueError):
        ssd.write_time_seconds(0)
