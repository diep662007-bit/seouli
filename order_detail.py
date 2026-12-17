from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class OrderDetail:
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    spice_level_id: Optional[int] = None
    note: Optional[str] = None

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Số lượng món phải lớn hơn 0.")
        if not isinstance(self.unit_price, Decimal):
            self.unit_price = Decimal(str(self.unit_price))
        if self.unit_price < Decimal("0"):
            raise ValueError("Đơn giá không được âm.")
        if self.note is not None:
            self.note = self.note.strip()

    @property
    def subtotal(self) -> Decimal:
        """Thành tiền của dòng món ăn = số lượng * đơn giá."""
        return self.unit_price * self.quantity

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "order_id": self.order_id,
            "product_id": self.product_id,
            "spice_level_id": self.spice_level_id,
            "quantity": self.quantity,
            "unit_price": str(self.unit_price),
            "subtotal": str(self.subtotal),
            "note": self.note,
        }