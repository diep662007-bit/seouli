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

import hashlib


def _seed_users_if_empty(repo: Any) -> None:
    if repo is None or not hasattr(repo, "get_all") or not hasattr(repo, "add"):
        return
    if repo.get_all():
        return

    try:
        from user import User
    except Exception:
        return

    demo_users = [
        ("admin", "Quản lý quán", UserRole.ADMIN, "123456"),
        ("thungan1", "Thu ngân 1", UserRole.CASHIER, "123456"),
        ("bep1", "Bếp trưởng", UserRole.STAFF, "123456"),
    ]
    for idx, (username, full_name, role, raw_pw) in enumerate(demo_users, start=1):
        pw_hash = AuthService.hash_password(raw_pw, salt="")
        try:
            u = User(
                id=idx,
                username=username,
                full_name=full_name,
                role=role,
                password_hash=pw_hash,
                is_active=True,
            )
        except TypeError:
            u = User(id=idx, username=username, role=role)
            setattr(u, "full_name", full_name)
            setattr(u, "password_hash", pw_hash)
            setattr(u, "is_active", True)
        repo.add(u)


_seed_users_if_empty(user_repo)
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


@app.get("/goimon.html")
def goimon_page() -> Any:
    return send_from_directory(BASE_DIR, "goimon.html")


@app.get("/nhanvien.html")
def nhanvien_page() -> Any:
    return send_from_directory(BASE_DIR, "nhanvien.html")


def _safe_list_repo(repo: Any) -> list[Any]:
    if repo is None:
        return []
    for method in ("get_all", "list_all", "find_all"):
        if hasattr(repo, method):
            try:
                res = getattr(repo, method)()
                if isinstance(res, dict):
                    return list(res.values())
                return list(res)
            except Exception:
                pass
    for attr in ("_items", "_data", "_tables", "_products", "_users", "items"):
        data = getattr(repo, attr, None)
        if isinstance(data, dict):
            return list(data.values())
        if isinstance(data, list):
            return data
    return []


@app.get("/api/tables")
def api_tables() -> Any:
    raw = _safe_list_repo(table_repo)
    items = [
        {
            "id": getattr(t, "id", getattr(t, "table_id", i + 1)),
            "name": getattr(t, "name", getattr(t, "table_name", f"Bàn {i + 1}")),
            "status": str(getattr(t, "status", "Trống")),
        }
        for i, t in enumerate(raw)
    ]
    if not items:
        items = [{"id": i, "name": f"Bàn {i}", "status": "Trống"} for i in range(1, 7)]
    return jsonify({"items": items})


@app.get("/api/products")
def api_products() -> Any:
    raw = _safe_list_repo(product_repo)
    items = [
        {
            "id": getattr(p, "id", getattr(p, "product_id", i + 1)),
            "name": getattr(p, "name", getattr(p, "product_name", f"Món {i + 1}")),
            "price": float(getattr(p, "price", getattr(p, "unit_price", 0)) or 0),
        }
        for i, p in enumerate(raw)
    ]
    if not items:
        items = [
        {"id": 1, "name": "Mỳ cay hải sản", "price": 55000},
        {"id": 2, "name": "Mỳ cay bò Mỹ", "price": 59000},
        {"id": 3, "name": "Mỳ cay thập cẩm", "price": 62000},
        {"id": 4, "name": "Mỳ cay bạch tuộc", "price": 60000},
        {"id": 5, "name": "Mỳ cay kim chi xúc xích", "price": 52000},
        {"id": 6, "name": "Mỳ cay sườn sụn", "price": 65000},
        {"id": 7, "name": "Kimbap chiên", "price": 35000},
        {"id": 8, "name": "Tokbokki phô mai", "price": 45000},
        {"id": 9, "name": "Trà đào cam sả", "price": 29000},
    ]
    return jsonify({"items": items})




@app.get("/api/users")
def api_users() -> Any:
    raw = _safe_list_repo(user_repo)
    items = [
        {
            "id": getattr(u, "id", getattr(u, "user_id", i + 1)),
            "username": getattr(u, "username", f"nv{i + 1}"),
            "full_name": getattr(u, "full_name", getattr(u, "name", f"Nhân viên {i + 1}")),
            "role": str(getattr(u, "role", "staff")),
            "status": str(getattr(u, "status", "Đang làm")),
        }
        for i, u in enumerate(raw)
    ]
    if not items:
        items = [{"id": 1, "username": "admin", "full_name": "Quản lý quán", "role": "manager", "status": "Đang làm"}]
    return jsonify({"items": items})


@app.post("/api/orders/create")
def api_create_order() -> Any:
    data = request.get_json(silent=True) or {}
    table_id = data.get("table_id")
    items = data.get("items") or []
    if not table_id or not items:
        return jsonify({"ok": False, "message": "Thiếu bàn hoặc danh sách món."}), 400
    return jsonify({"ok": True, "message": f"Đã nhận {len(items)} món cho bàn {table_id} (sẵn sàng nối order_repo)."})

@app.get("/api/combos")
def api_combos() -> Any:
    return jsonify([
        {"id": 1, "name": "Combo mỳ + trà", "price": 65000, "status": "dang_ban"},
        {"id": 2, "name": "Combo mỳ + trứng + trà", "price": 69000, "status": "dang_ban"},
        {"id": 3, "name": "Combo bạn bè", "price": 129000, "status": "ngung_ban"},
    ])


@app.get("/api/promotions")
def api_promotions() -> Any:
    return jsonify([
        {"id": 1, "type": "Khung giờ vàng", "detail": "Giảm 20% · 14:00–16:00", "status": "dang_chay"},
        {"id": 2, "type": "Mua 1 tặng 1", "detail": "Cuối tuần · tối đa 2 lượt/đơn", "status": "sap_dien_ra"},
        {"id": 3, "type": "Giảm theo món", "detail": "Giảm 5.000đ", "status": "dang_chay"},
    ])
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)