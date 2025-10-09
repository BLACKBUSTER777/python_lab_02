# storage_pkg/models.py
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import Dict

from .utils import PositiveFloat, validate_args

# дескрипторы применяются к атрибутам экземпляра через свойства в __post_init__
# Используем dataclass для удобства и читаемости

@dataclass
class StorageDevice(ABC):
    """
    Абстрактный базовый класс для устройств хранения.
    Все скорости в MB/s, ёмкость в GB, цена в валюте.
    """
    name: str
    capacity_gb: float
    price: float
    read_speed_mb_s: float
    write_speed_mb_s: float
    access_time_ms: float = 0.5  # среднее время доступа, мс (для упрощения)

    def to_dict(self) -> Dict:
        return asdict(self)

    def price_per_gb(self) -> float:
        if self.capacity_gb <= 0:
            return float('inf')
        return self.price / self.capacity_gb

    @validate_args
    def read_time_seconds(self, volume_gb: float) -> float:
        """
        Приблизительное время чтения указанного объёма (GB).
        Предполагаем последовательное чтение: time = volume_MB / read_speed_MB_s + access_time
        volume_gb -> MB = *1024
        """
        volume_mb = volume_gb * 1024.0
        if self.read_speed_mb_s <= 0:
            raise ValueError("read_speed_mb_s must be > 0")
        # включаем access_time один раз (упрощение)
        return volume_mb / self.read_speed_mb_s + (self.access_time_ms / 1000.0)

    @validate_args
    def write_time_seconds(self, volume_gb: float) -> float:
        """
        Аналогично для записи.
        """
        volume_mb = volume_gb * 1024.0
        if self.write_speed_mb_s <= 0:
            raise ValueError("write_speed_mb_s must be > 0")
        return volume_mb / self.write_speed_mb_s + (self.access_time_ms / 1000.0)

    def __repr__(self) -> str:
        return (f"{self.__class__.__name__}(name={self.name!r}, cap={self.capacity_gb}GB, "
                f"price={self.price}, r={self.read_speed_mb_s}MB/s, w={self.write_speed_mb_s}MB/s)")

    def __lt__(self, other: StorageDevice) -> bool:
        return self.price_per_gb() < other.price_per_gb()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, StorageDevice):
            return NotImplemented
        return self.to_dict() == other.to_dict()



# Конкретные устройства с рекомендуемыми/типичными параметрами
class HDD(StorageDevice):
    def __init__(self, name: str = "HDD", capacity_gb: float = 2000, price: float = 50.0,
                 read_speed_mb_s: float = 160.0, write_speed_mb_s: float = 150.0, access_time_ms: float = 8.0):
        super().__init__(name, capacity_gb, price, read_speed_mb_s, write_speed_mb_s, access_time_ms)


class SSD(StorageDevice):
    def __init__(self, name: str = "SSD", capacity_gb: float = 1000, price: float = 100.0,
                 read_speed_mb_s: float = 3500.0, write_speed_mb_s: float = 3000.0, access_time_ms: float = 0.05):
        # default NVMe-like speeds; user may override
        super().__init__(name, capacity_gb, price, read_speed_mb_s, write_speed_mb_s, access_time_ms)


class Flash(StorageDevice):
    def __init__(self, name: str = "Flash", capacity_gb: float = 256, price: float = 20.0,
                 read_speed_mb_s: float = 400.0, write_speed_mb_s: float = 200.0, access_time_ms: float = 0.1):
        # USB flash typical speeds (varies a lot).
        super().__init__(name, capacity_gb, price, read_speed_mb_s, write_speed_mb_s, access_time_ms)
