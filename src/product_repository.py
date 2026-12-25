from typing import Dict, List, Optional

from THUCJTHE import Product


class ProductRepository:
    """Quản lý lưu trữ và truy vấn món ăn/sản phẩm (Product)."""

    def __init__(self, initial_products: Optional[List[Product]] = None) -> None:
        self._items: Dict[int, Product] = {}
        self._next_id: int = 1
        if initial_products:
            for product in initial_products:
                self.add(product)

    def add(self, product: Product) -> Product:
        if product.id is None:
            product.id = self._next_id
            self._next_id += 1
        elif product.id in self._items:
            raise ValueError(f"Sản phẩm với id={product.id} đã tồn tại.")
        else:
            self._next_id = max(self._next_id, product.id + 1)

        self._items[product.id] = product
        return product

    def get_by_id(self, product_id: int) -> Optional[Product]:
        return self._items.get(product_id)

    def get_all(self, only_available: bool = False) -> List[Product]:
        products = list(self._items.values())
        if only_available:
            products = [p for p in products if p.is_available]
        return products

    def get_by_category(self, category_id: int) -> List[Product]:
        return [p for p in self._items.values() if p.category_id == category_id]

    def search_by_name(self, keyword: str) -> List[Product]:
        normalized = keyword.strip().lower()
        if not normalized:
            return self.get_all()
        return [
            p for p in self._items.values()
            if normalized in p.name.lower()
        ]

    def update(self, product: Product) -> Product:
        if product.id is None or product.id not in self._items:
            raise KeyError(f"Không tìm thấy sản phẩm với id={product.id}.")
        self._items[product.id] = product
        return product

    def delete(self, product_id: int) -> bool:
        if product_id not in self._items:
            return False
        del self._items[product_id]
        return True