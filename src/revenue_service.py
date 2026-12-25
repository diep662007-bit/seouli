from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional

from order import Order, OrderStatus


class RevenueService:
    def __init__(
        self,
        order_repo: Any,
        payment_repo: Optional[Any] = None,
        product_repo: Optional[Any] = None,
    ) -> None:
        self.order_repo = order_repo
        self.payment_repo = payment_repo
        self.product_repo = product_repo

    @staticmethod
    def _to_date(value: Any) -> Optional[date]:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            return datetime.fromisoformat(value).date()
        return None

    def _get_paid_orders(self) -> list[Order]:
        for name in ("find_by_status", "get_by_status", "list_by_status"):
            fn = getattr(self.order_repo, name, None)
            if callable(fn):
                orders = fn(OrderStatus.PAID)
                if not orders:
                    orders = fn(OrderStatus.PAID.value)
                return list(orders or [])

        for name in ("find_all", "get_all", "list_all"):
            fn = getattr(self.order_repo, name, None)
            if callable(fn):
                orders = fn() or []
                return [o for o in orders if o.status == OrderStatus.PAID]
        return []

    def _get_records_in_range(self, start_date: date, end_date: date) -> list[dict[str, Any]]:
        if start_date > end_date:
            raise ValueError("start_date không được lớn hơn end_date.")

        if self.payment_repo is not None:
            for name in ("find_by_date_range", "get_by_date_range"):
                fn = getattr(self.payment_repo, name, None)
                if callable(fn):
                    rows = fn(start_date, end_date) or []
                    records = []
                    for r in rows:
                        paid_at = r["paid_at"] if isinstance(r, dict) else getattr(r, "paid_at", None)
                        amount = (
                            r["total_amount"] if isinstance(r, dict) else getattr(r, "total_amount", Decimal("0"))
                        )
                        records.append(
                            {
                                "paid_date": self._to_date(paid_at),
                                "total_amount": Decimal(str(amount)),
                            }
                        )
                    return records

        records = []
        for order in self._get_paid_orders():
            paid_d = self._to_date(order.updated_at or order.created_at)
            if paid_d is not None and start_date <= paid_d <= end_date:
                records.append({"paid_date": paid_d, "total_amount": Decimal(str(order.total_amount))})
        return records

    def get_revenue_by_date(self, target_date: date) -> dict[str, Any]:
        records = self._get_records_in_range(target_date, target_date)
        total = sum((r["total_amount"] for r in records), Decimal("0"))
        return {
            "date": target_date.isoformat(),
            "order_count": len(records),
            "total_revenue": total,
        }

    def get_revenue_by_range(self, start_date: date, end_date: date) -> dict[str, Any]:
        records = self._get_records_in_range(start_date, end_date)
        daily_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
        daily_counts: dict[str, int] = defaultdict(int)

        for r in records:
            key = r["paid_date"].isoformat() if r["paid_date"] else "unknown"
            daily_totals[key] += r["total_amount"]
            daily_counts[key] += 1

        breakdown = {
            day: {"order_count": daily_counts[day], "revenue": daily_totals[day]}
            for day in sorted(daily_totals.keys())
        }
        return {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "order_count": len(records),
            "total_revenue": sum(daily_totals.values(), Decimal("0")),
            "daily_breakdown": breakdown,
        }

    def get_top_selling_items(self, limit: int = 5) -> list[dict[str, Any]]:
        stats: dict[str, dict[str, Any]] = defaultdict(
            lambda: {"quantity": 0, "revenue": Decimal("0")}
        )

        for order in self._get_paid_orders():
            for item in order.items:
                product_id = getattr(item, "product_id", None)
                name = getattr(item, "product_name", None) or getattr(item, "name", None)

                if not name and product_id is not None and self.product_repo is not None:
                    for fn_name in ("find_by_id", "get_by_id"):
                        fn = getattr(self.product_repo, fn_name, None)
                        if callable(fn):
                            prod = fn(product_id)
                            if prod is not None:
                                name = getattr(prod, "name", None)
                            break

                label = str(name or f"Product #{product_id}")
                qty = int(getattr(item, "quantity", 1))
                subtotal = Decimal(str(getattr(item, "subtotal", "0")))
                stats[label]["quantity"] += qty
                stats[label]["revenue"] += subtotal

        ranked = sorted(
            [{"name": k, **v} for k, v in stats.items()],
            key=lambda x: (x["quantity"], x["revenue"]),
            reverse=True,
        )
        return ranked[:limit]