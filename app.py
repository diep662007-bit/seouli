import importlib
import inspect
import json
import sys
import types
from datetime import date, datetime
from pathlib import Path
from typing import Any, Optional

from flask import Flask, Response, jsonify, render_template, request, send_from_directory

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

from auth_service import AuthError, AuthService, UserRole

for _mod in ("order_detail", "order", "user", "table"):
    try:
        _pkg_mod = importlib.import_module(f"{PACKAGE_NAME}.{_mod}")
        sys.modules.setdefault(_mod, _pkg_mod)
    except Exception:
        pass

from payment_service import PaymentService
from revenue_service import RevenueService

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "templates"),
    static_url_path="",
)
app.json.ensure_ascii = False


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


# --- State tạm thời cho luồng Gọi món / KDS / Thanh toán / Hóa đơn ---
ORDERS: list[dict[str, Any]] = []
ORDER_SEQ = 1

INVOICES: list[dict[str, Any]] = []
INVOICE_SEQ = 1

TABLES: dict[int, str] = {i: "empty" for i in range(1, 7)}  # "empty" | "occupied"


def _sync_table_status(table_id: Optional[int], status: str) -> None:
    if table_id is None:
        return
    tid = int(table_id)
    TABLES[tid] = status

    # Nếu có table_repo hỗ trợ cập nhật trạng thái thì đồng bộ luôn
    if table_repo is not None:
        repo_status = "occupied" if status == "occupied" else "empty"
        for method_name in ("set_status", "update_status"):
            if hasattr(table_repo, method_name):
                try:
                    getattr(table_repo, method_name)(tid, repo_status)
                    break
                except Exception:
                    pass


@app.get("/")
def index() -> Any:
    if (BASE_DIR / "templates" / "giaodien.html").is_file():
        return render_template("giaodien.html")
    return send_from_directory(BASE_DIR, "dashboard.html")


@app.get("/giao-dien")
def giao_dien() -> Any:
    return render_template("giaodien.html")


@app.get("/dashboard-cu")
def dashboard_cu() -> Any:
    return send_from_directory(BASE_DIR, "dashboard.html")


@app.get("/goimon.html")
def goimon_page() -> Any:
    return send_from_directory(BASE_DIR, "goimon.html")


@app.get("/nhanvien.html")
def nhanvien_page() -> Any:
    return send_from_directory(BASE_DIR, "nhanvien.html")


@app.get("/favicon.ico")
def favicon() -> Any:
    icon_path = BASE_DIR / "favicon.ico"
    if icon_path.is_file():
        return send_from_directory(BASE_DIR, "favicon.ico")
    return Response(status=204)


@app.get("/api/health")
def api_health() -> Any:
    return jsonify(
        {
            "status": "ok",
            "template_giaodien_exists": (BASE_DIR / "templates" / "giaodien.html").is_file(),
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


@app.get("/api/tables")
def api_list_tables() -> Any:
    items = [
        {
            "id": tid,
            "name": f"Bàn {tid}",
            "status": status,  # "empty" | "occupied" -> khớp goimon.html
        }
        for tid, status in TABLES.items()
    ]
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


@app.post("/api/orders/create")
def api_create_order() -> Any:
    global ORDER_SEQ
    payload = request.get_json(silent=True) or {}
    items = payload.get("items") or []
    table_id = payload.get("table_id")

    total = sum(float(i.get("price", 0)) * int(i.get("quantity", 1)) for i in items)
    order = {
        "id": ORDER_SEQ,
        "table_id": table_id,
        "table_name": f"Bàn {table_id}" if table_id is not None else "-",
        "items": items,
        "total": total,
        "status": "dang_lam",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    ORDER_SEQ += 1
    ORDERS.append(order)

    if table_id is not None:
        _sync_table_status(int(table_id), "occupied")

    return jsonify({"message": f"Đã gửi bếp đơn #{order['id']}!", "order": order}), 201


@app.get("/api/orders")
def api_list_orders() -> Any:
    status = request.args.get("status")
    if status == "all":
        return jsonify({"items": ORDERS})
    active = [o for o in ORDERS if o.get("status") not in ("paid", "da_thanh_toan")]
    return jsonify({"items": active})


@app.post("/api/orders/<int:order_id>/checkout")
def api_checkout_order(order_id: int) -> Any:
    global INVOICE_SEQ
    payload = request.get_json(silent=True) or {}
    method = payload.get("method", "cash")

    for o in ORDERS:
        if int(o.get("id", -1)) == int(order_id):
            if o.get("status") in ("paid", "da_thanh_toan"):
                return jsonify({"message": f"Đơn #{order_id} đã thanh toán trước đó."}), 200

            o["status"] = "da_thanh_toan"
            o["payment_method"] = method

            table_id = o.get("table_id")
            if table_id is not None:
                _sync_table_status(int(table_id), "empty")

            invoice = {
                "invoice_id": INVOICE_SEQ,
                "order_id": o["id"],
                "table_id": table_id,
                "table_name": o.get("table_name", "-"),
                "items": o.get("items", []),
                "total": o.get("total", 0),
                "payment_method": method,
                "paid_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            INVOICE_SEQ += 1
            INVOICES.append(invoice)

            return jsonify(
                {
                    "message": f"Đã thanh toán đơn #{order_id} & lưu hóa đơn #{invoice['invoice_id']}.",
                    "invoice": invoice,
                }
            ), 200

    return jsonify({"error": f"Không tìm thấy đơn #{order_id}"}), 404


@app.get("/api/invoices")
def api_list_invoices() -> Any:
    return jsonify({"items": INVOICES})


@app.get("/api/revenue/summary")
def api_revenue_summary() -> Any:
    total_invoices = sum(float(inv.get("total", 0) or 0) for inv in INVOICES)
    return jsonify(
        {
            "invoice_count": len(INVOICES),
            "total_revenue": total_invoices,
            "invoices": INVOICES,
        }
    )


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
STATE_FILE = BASE_DIR / "state.json"


@app.get("/api/state")
def api_get_state() -> Any:
    if not STATE_FILE.is_file():
        return jsonify({})
    return jsonify(json.loads(STATE_FILE.read_text(encoding="utf-8")))


@app.put("/api/state")
def api_save_state() -> Any:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Dữ liệu không hợp lệ"}), 400
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(STATE_FILE)
    return jsonify({"status": "saved"})
# ===== ĐĂNG NHẬP NHÂN VIÊN =====
import hmac
import secrets

from flask import session

app.secret_key = secrets.token_hex(32)  # khởi động lại server thì phải đăng nhập lại
STAFF_PASSWORD = "123455"

BRANCHES = [
    "22 Hoàng Hoa Thám - Hoàng Văn Thụ - TP Thái Nguyên",
    "86 Bắc Sơn - Phường Hoàng Văn Thụ - TP Thái Nguyên",
    "644 Phạm Văn Đồng - Phường Ba Hàng - TP Phổ Yên - Thái Nguyên",
    "40 Lê Thị Hà - KP8 - TT Hóc Môn - TP HCM",
    "203 Ngô Quyền - Tân Bình - TP Hải Dương",
    "46 Lê Lợi - Phường Vĩnh Trại - TP Lạng Sơn",
    "21-23 Ngô Văn Cảnh - Phường Hoàng Văn Thụ - TP Bắc Giang",
    "121 Nguyễn Du - P. Nông Trang - TP Việt Trì - Phú Thọ",
    "Ngã tư Nam Tiến - Quảng trường Vạn Xuân - TP Phổ Yên",
    "140 Nguyễn Thái Học - Phường Mỹ Bình - TP Long Xuyên - An Giang",
    "Khu 3 - TT Vĩnh Tường - Vĩnh Tường - Vĩnh Phúc",
    "11 Hoàng Diệu - P. Mỹ Hải - TP Phan Rang Tháp Chàm - Ninh Thuận",
    "354 Nguyễn Văn Cừ - P. Hưng Bình - TP Vinh - Nghệ An",
    "120 Nguyễn Phong Sắc - Thị xã Quế Võ - Bắc Ninh",
    "Số 23 Đường NH18 - KDC Hòa Lợi - P. Hòa Phú - TP Thủ Dầu Một - Bình Dương",
    "332 Thích Quảng Đức - P. Phú Cường - TP Thủ Dầu Một - Bình Dương",
    "1344 TL43 - P. Bình Chiểu - TP Thủ Đức",
    "55 Phan Chu Trinh - P. Khai Quang - TP Vĩnh Yên - Vĩnh Phúc",
    "254 Quang Trung - P. Quang Trung - TP Nam Định",
    "217 Phạm Ngọc Thạch - P. Lộc Sơn - TP Bảo Lộc",
    "251 Hoàng Văn Thụ - P. Đồng Quang - TP Thái Nguyên",
    "15A Hoàng Văn Thụ - P. An Đông - TP Huế - Tỉnh Thừa Thiên Huế",
]


@app.before_request
def require_staff_login() -> Any:
    if request.path == "/api/state" and not session.get("staff"):
        return jsonify({"error": "Chưa đăng nhập"}), 401
    return None


@app.get("/api/staff/branches")
def api_staff_branches() -> Any:
    return jsonify([{"id": i, "address": a} for i, a in enumerate(BRANCHES, start=1)])


@app.get("/api/staff/me")
def api_staff_me() -> Any:
    staff = session.get("staff")
    if not staff:
        return jsonify({"error": "Chưa đăng nhập"}), 401
    return jsonify(staff)


@app.post("/api/staff/login")
def api_staff_login() -> Any:
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    password = str(data.get("password", ""))
    branch = str(data.get("branch", ""))

    valid = {str(i): a for i, a in enumerate(BRANCHES, start=1)}
    if branch not in valid:
        return jsonify({"error": "Vui lòng chọn cơ sở"}), 400
    if not (len(phone) == 10 and phone.isdigit() and phone.startswith("0")):
        return jsonify({"error": "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0"}), 400
    if not name:
        return jsonify({"error": "Vui lòng nhập họ tên"}), 400
    if not hmac.compare_digest(password.encode(), STAFF_PASSWORD.encode()):
        return jsonify({"error": "Sai mật khẩu"}), 401

    staff = {"name": name, "phone": phone, "branch": int(branch), "address": valid[branch]}
    session["staff"] = staff
    return jsonify(staff)


@app.post("/api/staff/logout")
def api_staff_logout() -> Any:
    session.pop("staff", None)
    return jsonify({"status": "logged_out"})
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)