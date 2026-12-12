from __future__ import annotations

from decimal import Decimal
from typing import Optional

from THUCJTHE import Product, SpiceLevel


class OrderService:
    def __init__(self, product_repo=None, spice_level_repo=None) -> None:
        self.product_repo = product_repo
        self.spice_level_repo = spice_level_repo

    # ==========================================================
    # OMCS-11: Tạo chi tiết gọi món (CHI_TIET_DON_HANG)
    # ==========================================================
    def create_order_item(
        self,
        product_id: int,
        quantity: int = 1,
        spice_level_id: Optional[int] = None,
        note: str = "",
    ) -> dict:
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("Số lượng món phải là số nguyên lớn hơn 0.")

        if self.product_repo is None:
            raise ValueError("Chưa truyền product_repo vào OrderService.")

        product: Optional[Product] = self.product_repo.get_by_id(product_id)
        if not product:
            raise ValueError(f"Không tìm thấy món ăn có id = {product_id}.")

        if not product.is_available:
            raise ValueError(
                f"Món '{product.name}' hiện không còn bán (trạng thái: {product.status.value})."
            )

        if product.has_spice_level and spice_level_id is None:
            raise ValueError(f"Món '{product.name}' bắt buộc phải chọn cấp độ cay.")

        spice_level: Optional[SpiceLevel] = None
        spice_code: Optional[str] = None
        spice_name: Optional[str] = None
        surcharge = Decimal("0")

        if spice_level_id is not None:
            if not product.has_spice_level:
                raise ValueError(f"Món '{product.name}' không hỗ trợ chọn cấp độ cay.")

            if self.spice_level_repo is None:
                raise ValueError("Chưa truyền spice_level_repo vào OrderService.")

            spice_level = self.spice_level_repo.get_by_id(spice_level_id)
            if not spice_level:
                raise ValueError(f"Không tìm thấy cấp độ cay có id = {spice_level_id}.")

            spice_code = spice_level.code
            spice_name = spice_level.name
            surcharge = spice_level.surcharge

        unit_price = product.unit_price(spice_level)
        line_total = unit_price * Decimal(quantity)

        return {
            "product_id": product.id,
            "product_name": product.name,
            "spice_level_id": spice_level_id,
            "spice_code": spice_code,
            "spice_name": spice_name,
            "quantity": quantity,
            "base_price": product.price,
            "surcharge": surcharge,
            "unit_price": unit_price,
            "line_total": line_total,
            "note": note.strip(),
            "kitchen_status": "ChoCheBien",
        }

    # ==========================================================
    # OMCS-3: Quản lý giỏ gọi món & Tính tổng tiền
    # ==========================================================
    def add_item_to_cart(self, cart: list[dict], new_item: dict) -> list[dict]:
        for item in cart:
            if (
                item["product_id"] == new_item["product_id"]
                and item["spice_level_id"] == new_item["spice_level_id"]
                and item["note"] == new_item["note"]
            ):
                item["quantity"] += new_item["quantity"]
                item["line_total"] = item["unit_price"] * Decimal(item["quantity"])
                return cart

        cart.append(new_item)
        return cart

    def update_item_quantity(self, cart: list[dict], index: int, new_quantity: int) -> list[dict]:
        if not (0 <= index < len(cart)):
            raise IndexError("Vị trí món trong giỏ không hợp lệ.")

        if new_quantity <= 0:
            cart.pop(index)
        else:
            cart[index]["quantity"] = new_quantity
            cart[index]["line_total"] = cart[index]["unit_price"] * Decimal(new_quantity)

        return cart

    def remove_item(self, cart: list[dict], index: int) -> list[dict]:
        if not (0 <= index < len(cart)):
            raise IndexError("Vị trí món trong giỏ không hợp lệ.")

        cart.pop(index)
        return cart

    def calculate_total(self, cart: list[dict], discount: Decimal | int | float = 0) -> dict:
        discount_dec = discount if isinstance(discount, Decimal) else Decimal(str(discount))
        if discount_dec < 0:
            raise ValueError("Tiền giảm giá không được âm.")

        subtotal = sum((item["line_total"] for item in cart), Decimal("0"))
        final_total = max(Decimal("0"), subtotal - discount_dec)

        return {
            "total_items": sum(item["quantity"] for item in cart),
            "subtotal": subtotal,
            "discount": discount_dec,
            "final_total": final_total,
        }
