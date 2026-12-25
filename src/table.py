from dataclasses import dataclass
from enum import Enum


class TableStatus(str, Enum):
    AVAILABLE = "available"   # Bàn trống
    OCCUPIED = "occupied"     # Đang phục vụ
    RESERVED = "reserved"     # Đã đặt trước


@dataclass
class Table:
    id: int
    name: str
    capacity: int
    status: TableStatus = TableStatus.AVAILABLE
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("Tên bàn không được để trống.")
        if self.capacity <= 0:
            raise ValueError("Sức chứa của bàn phải lớn hơn 0.")
        if not isinstance(self.status, TableStatus):
            self.status = TableStatus(self.status)
        self.name = self.name.strip()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "capacity": self.capacity,
            "status": self.status.value,
            "is_active": self.is_active,
        }