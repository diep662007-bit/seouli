from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Optional

from order import Order, OrderStatus
from table import Table, TableStatus

try:
    from THUCJTHE import ProductStatus
except ImportError:
    ProductStatus = None


class PaymentMethod(str, Enum):
    CASH = "cash"
    CARD = "card"
    TRANSFER = "transfer"
    MOMO = "momo"
    VNPAY = "vnpay"


class PaymentError(Exception):
    """Lỗi nghiệp vụ thanh toán."""


@dataclass
class PaymentRecord:
    order_id: int
    table_id: int
    subtotal: Decimal
    discount: Decimal
    vat_rate: Decimal
    total_amount: Decimal
    method: PaymentMethod
    amount_given: Decimal
    change_amount: Decimal
    paid_by: Optional[int]
    paid_at: datetime


class PaymentService:
    def __init__(
        self,
        order_repo: Any,
        table_repo: Any,
        payment_repo: Optional[Any] = None,
        product_repo: Optional[Any] = None,
    ) -> None:
        self.order_repo = order_repo
        self.table_repo = table_repo
        self.payment_repo = payment_repo
        self.product_repo = product_repo

    @staticmethod
    def _to_decimal(value: Any) -> Decimal:
        return value if isinstance(value, Decimal) else Decimal(str(value))

    def _call_repo(self, repo: Any, names: tuple[str, ...], *args, **kwargs) -> Any:
        for name in names:
            fn = getattr(repo, name, None)
            if callable(fn):
                return fn(*args, **kwargs)
        raise AttributeError(f"{type(repo).__name__} thiếu method: {', '.join(names)}")

    def _validate_products(self, order: Order) -> None:
        if self.product_repo is None or ProductStatus is None:
            return
        for item in order.items:
            product_id = getattr(item, "product_id", None)
            if product_id is None:
                continue
            product = self._call_repo(self.product_repo, ("find_by_id", "get_by_id"), product_id)
            if product is not None and getattr(product, "status", None) == ProductStatus.DISCONTINUED:
                raise PaymentError(f"Món '{product.name}' đã ngừng bán, không thể thanh toán.")

    def calculate_total(
        self,
        order: Order,
        discount: Any = Decimal("0"),
        vat_rate: Any = Decimal("0"),
    ) -> tuple[Decimal, Decimal]:
        discount_dec = self._to_decimal(discount)
        vat_dec = self._to_decimal(vat_rate)

        if discount_dec < Decimal("0"):
            raise PaymentError("Giảm giá không được âm.")
        if vat_dec < Decimal("0"):
            raise PaymentError("Thuế VAT không được âm.")

        subtotal = order.recalculate_total() if order.items else self._to_decimal(order.total_amount)
        after_discount = max(Decimal("0"), subtotal - discount_dec)
        total_amount = (after_discount * (Decimal("1") + vat_dec)).quantize(Decimal("1"))
        return subtotal, total_amount

    def _release_table(self, table_id: int) -> bool:
        if self.table_repo is None:
            return False
        table: Optional[Table] = self._call_repo(
            self.table_repo, ("find_by_id", "get_by_id", "get_table_by_id"), table_id
        )
        if table is None:
            return False
        table.status = TableStatus.AVAILABLE
        self._call_repo(self.table_repo, ("update", "save", "update_status"), table)
        return True

    def checkout(
        self,
        order_id: int,
        method: PaymentMethod | str = PaymentMethod.CASH,
        amount_given: Optional[Any] = None,
        discount: Any = Decimal("0"),
        vat_rate: Any = Decimal("0"),
        paid_by: Optional[int] = None,
    ) -> dict[str, Any]:
        payment_method = (
            method if isinstance(method, PaymentMethod) else PaymentMethod(str(method).strip().lower())
        )

        order: Optional[Order] = self._call_repo(
            self.order_repo, ("find_by_id", "get_by_id", "get_order_by_id"), order_id
        )
        if order is None:
            raise PaymentError(f"Không tìm thấy đơn hàng #{order_id}.")

        if order.status == OrderStatus.PAID:
            raise PaymentError(f"Đơn hàng #{order_id} đã được thanh toán.")
        if order.status == OrderStatus.CANCELLED:
            raise PaymentError(f"Đơn hàng #{order_id} đã bị hủy.")

        self._validate_products(order)

        subtotal, total_amount = self.calculate_total(order, discount=discount, vat_rate=vat_rate)
        discount_dec = self._to_decimal(discount)
        vat_dec = self._to_decimal(vat_rate)

        given_dec = total_amount if amount_given is None else self._to_decimal(amount_given)
        if payment_method == PaymentMethod.CASH and given_dec < total_amount:
            raise PaymentError(
                f"Tiền khách đưa chưa đủ. Cần {total_amount:,.0f}đ, nhận {given_dec:,.0f}đ."
            )

        change_amount = (
            max(Decimal("0"), given_dec - total_amount)
            if payment_method == PaymentMethod.CASH
            else Decimal("0")
        )
        paid_at = datetime.now()

        record = PaymentRecord(
            order_id=order.id,
            table_id=order.table_id,
            subtotal=subtotal,
            discount=discount_dec,
            vat_rate=vat_dec,
            total_amount=total_amount,
            method=payment_method,
            amount_given=given_dec,
            change_amount=change_amount,
            paid_by=paid_by,
            paid_at=paid_at,
        )

        if self.payment_repo is not None:
            self._call_repo(self.payment_repo, ("save", "create", "add"), record)

        order.total_amount = total_amount
        order.status = OrderStatus.PAID
        order.updated_at = paid_at
        self._call_repo(self.order_repo, ("update", "save", "update_status"), order)

        table_released = self._release_table(order.table_id)
        return {
            "payment": record,
            "order_status": order.status,
            "table_released": table_released,
        }