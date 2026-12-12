"""
Lớp thực thể (entity) cho hệ thống quản lý mì cay Seouly.

- Product    <-> bảng dbo.MON_AN
- SpiceLevel <-> bảng dbo.CAP_DO_CAY
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Optional


class ProductStatus(str, Enum):
    """Trạng thái món (cột MON_AN.trang_thai)."""
    AVAILABLE = "ConHang"      # Còn hàng
    OUT_OF_STOCK = "HetMon"    # Hết món
    DISCONTINUED = "NgungBan"  # Ngừng bán


def _to_decimal(value) -> Decimal:
    """Chuyển int/float/str sang Decimal (qua str để tránh sai số float)."""
    return value if isinstance(value, Decimal) else Decimal(str(value))


# ======================================================================
# SpiceLevel  <->  CAP_DO_CAY
# ======================================================================
@dataclass
class SpiceLevel:
    code: str                          # ma_cap_do   (VD: "CAP_3")
    name: str                          # ten_cap_do  (VD: "Cấp 3 - Cay vừa")
    surcharge: Decimal = Decimal("0")  # phu_phi     (VND)
    description: Optional[str] = None  # mo_ta
    id: Optional[int] = None           # cap_do_id

    def __post_init__(self) -> None:
        self.surcharge = _to_decimal(self.surcharge)
        self._validate()

    def _validate(self) -> None:
        if not self.code or not self.code.strip():
            raise ValueError("Mã cấp độ cay không được để trống")
        if len(self.code) > 20:
            raise ValueError("Mã cấp độ cay tối đa 20 ký tự")
        if not self.name or not self.name.strip():
            raise ValueError("Tên cấp độ cay không được để trống")
        if len(self.name) > 50:
            raise ValueError("Tên cấp độ cay tối đa 50 ký tự")
        if self.surcharge < 0:                      # chk_cap_do_phu_phi
            raise ValueError("Phụ phí không được âm")

    @property
    def has_surcharge(self) -> bool:
        return self.surcharge > 0

    def __str__(self) -> str:
        extra = f" (+{self.surcharge:,.0f}đ)" if self.has_surcharge else ""
        return f"{self.name}{extra}"


# ======================================================================
# Product  <->  MON_AN
# ======================================================================
@dataclass
class Product:
    category_id: int                       # danh_muc_id
    name: str                              # ten_mon
    price: Decimal                         # gia_ban (VND)
    has_spice_level: bool = False          # co_cap_do_cay
    status: ProductStatus = ProductStatus.AVAILABLE  # trang_thai
    id: Optional[int] = None               # mon_id

    def __post_init__(self) -> None:
        self.price = _to_decimal(self.price)
        if not isinstance(self.status, ProductStatus):
            self.status = ProductStatus(self.status)
        self._validate()

    def _validate(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("Tên món không được để trống")
        if len(self.name) > 120:
            raise ValueError("Tên món tối đa 120 ký tự")
        if self.price < 0:                          # chk_mon_gia_ban
            raise ValueError("Giá bán không được âm")

    # ------------------------- nghiệp vụ -------------------------
    @property
    def is_available(self) -> bool:
        return self.status == ProductStatus.AVAILABLE

    def mark_out_of_stock(self) -> None:
        self.status = ProductStatus.OUT_OF_STOCK

    def mark_available(self) -> None:
        self.status = ProductStatus.AVAILABLE

    def discontinue(self) -> None:
        self.status = ProductStatus.DISCONTINUED

    def unit_price(self, spice_level: Optional[SpiceLevel] = None) -> Decimal:
        """
        Đơn giá thực tế = giá bán + phụ phí cấp độ cay.
        - Món không có cấp độ cay mà truyền spice_level -> báo lỗi.
        - Khớp với CHI_TIET_DON_HANG.don_gia khi lưu đơn.
        """
        if spice_level is None:
            return self.price
        if not self.has_spice_level:
            raise ValueError(f"Món '{self.name}' không hỗ trợ chọn cấp độ cay")
        return self.price + spice_level.surcharge

    def __str__(self) -> str:
        return f"{self.name} - {self.price:,.0f}đ [{self.status.value}]"



if __name__ == "__main__":
    cap0 = SpiceLevel("CAP_0", "Cấp 0 - Không cay")
    cap5 = SpiceLevel("CAP_5", "Cấp 5 - Rất cay", 5_000, "Dành cho người ăn cay giỏi")

    mi_hai_san = Product(category_id=1, name="Mì cay hải sản", price=59_000, has_spice_level=True)
    tra_dao = Product(category_id=2, name="Trà đào", price=25_000)

    print(cap5)                              # Cấp 5 - Rất cay (+5,000đ)
    print(mi_hai_san)                        # Mì cay hải sản - 59,000đ [ConHang]
    print(mi_hai_san.unit_price(cap0))       # 59000
    print(mi_hai_san.unit_price(cap5))       # 64000

    try:
        tra_dao.unit_price(cap5)
    except ValueError as e:
        print("Lỗi:", e)

    mi_hai_san.mark_out_of_stock()
    print("Còn bán?", mi_hai_san.is_available)   # False