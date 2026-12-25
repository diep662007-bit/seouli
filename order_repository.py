from typing import Any, Dict, List, Optional

from exceptions import DuplicateEntityError, EntityNotFoundError, InvalidEntityError
from order import Order
from order_detail import OrderDetail


class OrderRepository:
    """Quản lý lưu trữ và truy vấn đơn hàng (Order) và chi tiết đơn (OrderDetail)."""

    def __init__(self, initial_orders: Optional[List[Order]] = None) -> None:
        self._items: Dict[int, Order] = {}
        self._next_id: int = 1
        if initial_orders:
            for item in initial_orders:
                self.add(item)

    def add(self, order: Order) -> Order:
        order_id = getattr(order, "id", None)
        if order_id is None:
            order.id = self._next_id
            order_id = self._next_id
            self._next_id += 1
        elif not isinstance(order_id, int) or order_id <= 0:
            raise InvalidEntityError("ID đơn hàng phải là số nguyên dương.")
        elif order_id in self._items:
            raise DuplicateEntityError(f"Đơn hàng với id={order_id} đã tồn tại.")
        else:
            self._next_id = max(self._next_id, order_id + 1)

        self._items[order_id] = order
        return order

    def next_id(self) -> int:
        while self._next_id in self._items:
            self._next_id += 1
        return self._next_id

    def get_by_id(self, order_id: int) -> Optional[Order]:
        return self._items.get(order_id)

    def get_all(self) -> List[Order]:
        return list(self._items.values())

    def get_by_table_id(self, table_id: int) -> List[Order]:
        return [
            item for item in self._items.values()
            if getattr(item, "table_id", None) == table_id
        ]

    def get_by_user_id(self, user_id: int) -> List[Order]:
        return [
            item for item in self._items.values()
            if getattr(item, "user_id", None) == user_id
        ]

    def get_by_status(self, status: Any) -> List[Order]:
        target_value = status.value if hasattr(status, "value") else status
        return [
            item for item in self._items.values()
            if (
                getattr(item, "status", None).value
                if hasattr(getattr(item, "status", None), "value")
                else getattr(item, "status", None)
            ) == target_value
        ]

    def add_detail(self, order_id: int, detail: OrderDetail) -> Order:
        order = self.get_by_id(order_id)
        if order is None:
            raise EntityNotFoundError(f"Không tìm thấy đơn hàng với id={order_id}.")

        details = getattr(order, "details", None)
        if details is None:
            details = getattr(order, "items", None)
        if details is None or not isinstance(details, list):
            raise InvalidEntityError("Đối tượng Order chưa có danh sách chi tiết dạng list ('details' hoặc 'items').")

        details.append(detail)
        return order

    def get_details(self, order_id: int) -> List[OrderDetail]:
        order = self.get_by_id(order_id)
        if order is None:
            raise EntityNotFoundError(f"Không tìm thấy đơn hàng với id={order_id}.")

        details = getattr(order, "details", None)
        if details is None:
            details = getattr(order, "items", None)
        return list(details) if isinstance(details, list) else []

    def update(self, order: Order) -> Order:
        order_id = getattr(order, "id", None)
        if order_id is None or not isinstance(order_id, int) or order_id <= 0:
            raise InvalidEntityError("ID đơn hàng phải là số nguyên dương.")
        if order_id not in self._items:
            raise EntityNotFoundError(f"Không tìm thấy đơn hàng với id={order_id}.")
        self._items[order_id] = order
        return order

    def delete(self, order_id: int) -> bool:
        if order_id not in self._items:
            return False
        del self._items[order_id]
        return True