import importlib
import inspect
import sys
import types
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any, Optional

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
PACKAGE_NAME = BASE_DIR.name

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
if str(BASE_DIR.parent) not in sys.path:
    sys.path.insert(0, str(BASE_DIR.parent))

# Đảm bảo relative import kiểu "from .order_detail import OrderDetail" trong order.py luôn hoạt động
if __package__ in (None, ""):
    pkg = sys.modules.get(PACKAGE_NAME)
    if pkg is None:
        pkg = types.ModuleType(PACKAGE_NAME)
        pkg.__path__ = [str(BASE_DIR)]
        sys.modules[PACKAGE_NAME] = pkg
    __package__ = PACKAGE_NAME

from auth_service import AuthError, AuthService, PermissionDeniedError, UserRole

for _mod in ("order_detail", "order", "user", "table"):
    try:
        _pkg_mod = importlib.import_module(f"{PACKAGE_NAME}.{_mod}")
        sys.modules.setdefault(_mod, _pkg_mod)
    except Exception:
        pass

from payment_service import PaymentError, PaymentService
from revenue_service import RevenueService

app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")


def _safe_import_repo(module_name: str, class_name: str, db_conn: Optional[Any] = None) -> Optional[Any]:
    try:
        mod = __import__(module_name, fromlist=[class_name])
        cls = getattr(mod, class_name, None)
        if cls is None:
            return None
        sig = inspect.signature(cls.__init__)
        params = [p for p in sig.parameters.values() if p.name != "self"]
        required = [
            p for p in params
            if p.default is inspect.Parameter.empty
            and p.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)
        ]
        if not required:
            return cls()
        if db_conn is not None:
            return cls(db_conn)
        return None
    except Exception as exc:
        print(f"[WARN] Không khởi tạo được {module_name}.{class_name}: {exc}")
        return None


# Nếu repo của bạn có hàm tạo connection DB, gắn vào đây; để None nếu repo tự mở kết nối
DB_CONN = None

user_repo = _safe_import_repo("user_repository", "UserRepository", DB_CONN)
order_repo = _safe_import_repo("order_repository", "OrderRepository", DB_CONN)
table_repo = _safe_import_repo("table_repository", "TableRepository", DB_CONN)
product_repo = _safe_import_repo("product_repository", "ProductRepository", DB_CONN)

auth_service = AuthService(user_repo=user_repo)
payment_service = PaymentService(
    order_repo=order_repo,
    table_repo=table_repo,
    product_repo=product_repo,
)
revenue_service = RevenueService(
    order_repo=order_repo,
    product_repo=product_repo,
)


@app.get("/")
def index() -> Any:
    return send_from_directory(BASE_DIR, "dashboard.html")


@app.get("/api/health")
def api_health() -> Any:
    return jsonify(
        {
            "status": "ok",
            "repos": {
                "user_repo": user_repo is not None,
                "order_repo": order_repo is not None,
                "table_repo": table_repo is not None,
                "product_repo": product_repo is not None,
            },
        }
    )


@app.post("/api/auth/login")
def api_login() -> Any:
    data = request.get_json(force=True) or {}
    try:
        user = auth_service.login(
            username=data.get("username", ""),
            password=data.get("password", ""),
            salt=data.get("salt", ""),
        )
        return jsonify({"username": user.username, "role": user.role.value})
    except (AuthError, AttributeError) as exc:
        return jsonify({"error": str(exc)}), 401


@app.post("/api/auth/logout")
def api_logout() -> Any:
    auth_service.logout()
    return jsonify({"status": "logged_out"})


@app.post("/api/orders/<int:order_id>/checkout")
def api_checkout(order_id: int) -> Any:
    data = request.get_json(force=True) or {}
    try:
        auth_service.require_role([UserRole.ADMIN, UserRole.CASHIER, UserRole.STAFF])
        result = payment_service.checkout(
            order_id=order_id,
            method=data.get("method", "cash"),
            amount_given=data.get("amount_given"),
            discount=Decimal(str(data.get("discount", "0"))),
            vat_rate=Decimal(str(data.get("vat_rate", "0"))),
            paid_by=getattr(auth_service.current_user, "id", None),
        )
        rec = result["payment"]
        return jsonify(
            {
                "order_id": rec.order_id,
                "total_amount": str(rec.total_amount),
                "change_amount": str(rec.change_amount),
                "order_status": result["order_status"].value,
                "table_released": result["table_released"],
            }
        )
    except (AuthError, PermissionDeniedError) as exc:
        return jsonify({"error": str(exc)}), 403
    except (PaymentError, AttributeError) as exc:
        return jsonify({"error": str(exc)}), 400


@app.get("/api/revenue/daily")
def api_revenue_daily() -> Any:
    target = date.fromisoformat(request.args.get("date", date.today().isoformat()))
    data = revenue_service.get_revenue_by_date(target)
    data["total_revenue"] = str(data["total_revenue"])
    return jsonify(data)


@app.get("/api/revenue/range")
def api_revenue_range() -> Any:
    start = date.fromisoformat(request.args["start_date"])
    end = date.fromisoformat(request.args["end_date"])
    data = revenue_service.get_revenue_by_range(start, end)
    data["total_revenue"] = str(data["total_revenue"])
    for day_info in data["daily_breakdown"].values():
        day_info["revenue"] = str(day_info["revenue"])
    return jsonify(data)


@app.get("/api/revenue/top-items")
def api_top_items() -> Any:
    limit = int(request.args.get("limit", "5"))
    rows = revenue_service.get_top_selling_items(limit=limit)
    for row in rows:
        row["revenue"] = str(row["revenue"])
    return jsonify(rows)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)