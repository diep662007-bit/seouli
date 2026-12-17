from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Optional

from .order_detail import OrderDetail


class OrderStatus(str, Enum):
    PENDING = "pending"       # Chờ chế biến
    PREPARING = "preparing"   # Đang làm món
    SERVED = "served"         # Đã lên món
    PAID = "paid"             # Đã thanh toán
    CANCELLED = "cancelled"   # Đã hủy


@dataclass
class Order:
    id: int
    table_id: int
    user_id: int
    status: OrderStatus = OrderStatus.PENDING
    items: List[OrderDetail] = field(default_factory=list)
    total_amount: Decimal = Decimal("0")
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if not isinstance(self.status, OrderStatus):
            self.status = OrderStatus(self.status)
        if not isinstance(self.total_amount, Decimal):
            self.total_amount = Decimal(str(self.total_amount))
        if self.total_amount < Decimal("0"):
            raise ValueError("Tổng tiền đơn hàng không được âm.")
        if self.items and self.total_amount == Decimal("0"):
            self.recalculate_total()

    def recalculate_total(self) -> Decimal:
        """Tính lại tổng tiền đơn hàng từ danh sách OrderDetail."""
        self.total_amount = sum(
            (item.subtotal for item in self.items),
            Decimal("0"),
        )
        return self.total_amount

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "table_id": self.table_id,
            "user_id": self.user_id,
            "status": self.status.value,
            "total_amount": str(self.total_amount),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "items": [item.to_dict() for item in self.items],
        }