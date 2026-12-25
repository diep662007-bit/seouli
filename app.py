import importlib
import inspect
import sys
import types
from datetime import date, datetime
from pathlib import Path
from typing import Any, Optional

from flask import Flask, Response, jsonify, request, send_from_directory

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

app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")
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

# chèn ảnh
# ==============================================================================
# PHẦN THÊM MỚI: TRANG CHỦ SEOULY (KHÔNG SỬA CODE CŨ)
# ==============================================================================

SEOULY_IMAGE_CANDIDATES: dict[str, list[str]] = {
    "logo": [
        "462306030_2893425654129300_7610963668394217364_n.jpg",
        "logo.jpg",
        "logo.png",
    ],
    "banner": [
        "472787220_122135504420552997_6222105991622965372_n.jpg",
        "banner.jpg",
        "banner.png",
    ],
    "store": [
        "645808065_122217303284552997_1631105099003711401_n.jpg",
        "store.jpg",
        "store.png",
    ],
}


@app.get("/seouly-assets/<asset_key>")
def seouly_assets(asset_key: str) -> Any:
    candidates = SEOULY_IMAGE_CANDIDATES.get(asset_key, [])
    search_dirs = [BASE_DIR, BASE_DIR / "images", BASE_DIR / "static", BASE_DIR / "assets"]
    for folder in search_dirs:
        if not folder.is_dir():
            continue
        for filename in candidates:
            target = folder / filename
            if target.is_file():
                return send_from_directory(folder, filename)
    return Response("Không tìm thấy ảnh", status=404)


@app.get("/api/store-info")
def api_store_info() -> Any:
    return jsonify(
        {
            "brand": "SEOULY AVDN",
            "tagline": "Mỳ Cay - Lẩu Thái - Lẩu Kim Chi",
            "address": "15 Hoàng Văn Thụ, Phường An Đông, TP Huế",
            "hotline": "033.81.81.189",
            "images": {
                "logo": "/seouly-assets/logo",
                "banner": "/seouly-assets/banner",
                "store": "/seouly-assets/store",
            },
        }
    )


SEOULY_HOMEPAGE_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Mỳ Cay Seouly Huế - 15 Hoàng Văn Thụ</title>
  <style>
    :root {
      --red-primary: #b8121b;
      --red-dark: #7d090f;
      --gold: #f5b800;
      --black: #141414;
      --bg-warm: #faf5f0;
      --text-main: #222222;
      --text-muted: #5c5c5c;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: 'Segoe UI', Roboto, Arial, sans-serif;
    }

    body {
      background: var(--bg-warm);
      color: var(--text-main);
      line-height: 1.6;
    }

    /* Thanh thông tin trên cùng */
    .topbar {
      background: var(--red-dark);
      color: #fff;
      font-size: 0.88rem;
      padding: 8px 6%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
    }

    .topbar strong {
      color: var(--gold);
    }

    /* Header chính */
    header {
      background: var(--black);
      border-bottom: 3px solid var(--red-primary);
      padding: 12px 6%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      position: sticky;
      top: 0;
      z-index: 999;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      text-decoration: none;
    }

    .brand img {
      width: 56px;
      height: 56px;
      border-radius: 50%;
      border: 2px solid var(--gold);
      background: #fff;
      object-fit: cover;
    }

    .brand-name {
      color: var(--gold);
      font-size: 1.35rem;
      font-weight: 800;
      letter-spacing: 1px;
    }

    .brand-sub {
      color: #e5e5e5;
      font-size: 0.78rem;
      text-transform: uppercase;
    }

    nav {
      display: flex;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }

    nav a {
      color: #fff;
      text-decoration: none;
      font-weight: 600;
      font-size: 0.94rem;
      text-transform: uppercase;
      transition: color 0.2s;
    }

    nav a:hover {
      color: var(--gold);
    }

    .nav-cta {
      background: var(--red-primary);
      padding: 8px 18px;
      border-radius: 999px;
      border: 1px solid var(--gold);
    }

    .nav-cta:hover {
      background: var(--gold);
      color: var(--black);
    }

    /* Banner chính */
    .hero {
      position: relative;
      min-height: 460px;
      background: url('/seouly-assets/banner') center/cover no-repeat;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      color: #fff;
      padding: 40px 20px;
    }

    .hero::before {
      content: "";
      position: absolute;
      inset: 0;
      background: linear-gradient(180deg, rgba(20, 20, 20, 0.62) 0%, rgba(125, 9, 15, 0.72) 100%);
    }

    .hero-inner {
      position: relative;
      z-index: 2;
      max-width: 820px;
    }

    .hero-badge {
      display: inline-block;
      background: rgba(245, 184, 0, 0.2);
      border: 1px solid var(--gold);
      color: var(--gold);
      padding: 5px 16px;
      border-radius: 999px;
      font-size: 0.88rem;
      font-weight: 700;
      margin-bottom: 14px;
      text-transform: uppercase;
    }

    .hero h1 {
      font-size: 2.7rem;
      color: var(--gold);
      text-transform: uppercase;
      text-shadow: 0 3px 12px rgba(0, 0, 0, 0.75);
      margin-bottom: 12px;
    }

    .hero p {
      font-size: 1.1rem;
      color: #f4f4f4;
      margin-bottom: 26px;
    }

    .hero-actions {
      display: flex;
      justify-content: center;
      gap: 14px;
      flex-wrap: wrap;
    }

    .btn {
      display: inline-block;
      padding: 12px 26px;
      border-radius: 30px;
      font-weight: 700;
      text-decoration: none;
      transition: 0.25s;
    }

    .btn-red {
      background: var(--red-primary);
      color: #fff;
      border: 2px solid var(--gold);
    }

    .btn-red:hover {
      background: var(--gold);
      color: var(--black);
    }

    .btn-outline {
      background: rgba(255, 255, 255, 0.12);
      color: #fff;
      border: 2px solid #fff;
    }

    .btn-outline:hover {
      background: #fff;
      color: var(--black);
    }

    /* Các section nội dung */
    .section {
      max-width: 1180px;
      margin: 0 auto;
      padding: 54px 20px;
    }

    .section-head {
      text-align: center;
      margin-bottom: 34px;
    }

    .section-head h2 {
      color: var(--red-primary);
      font-size: 1.95rem;
      text-transform: uppercase;
      margin-bottom: 8px;
    }

    .section-head .line {
      width: 84px;
      height: 4px;
      background: var(--gold);
      margin: 0 auto;
      border-radius: 4px;
    }

    /* Khối không gian quán */
    .store-box {
      display: grid;
      grid-template-columns: 1.05fr 1fr;
      gap: 32px;
      align-items: center;
      background: #fff;
      padding: 28px;
      border-radius: 16px;
      border-top: 5px solid var(--red-primary);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
    }

    .store-box img {
      width: 100%;
      border-radius: 12px;
      object-fit: cover;
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
    }

    .store-info h3 {
      color: var(--red-dark);
      font-size: 1.55rem;
      margin-bottom: 12px;
    }

    .store-info p {
      margin-bottom: 12px;
      color: var(--text-muted);
    }

    .store-meta {
      list-style: none;
      margin: 14px 0 18px;
    }

    .store-meta li {
      padding: 6px 0;
      border-bottom: 1px dashed #e5dcd5;
      font-size: 0.98rem;
    }

    /* Lưới thẻ món ăn / combo / khuyến mãi */
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
      gap: 20px;
    }

    .card {
      background: #fff;
      border-radius: 14px;
      padding: 20px;
      border-left: 5px solid var(--red-primary);
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: transform 0.2s, box-shadow 0.2s;
    }

    .card:hover {
      transform: translateY(-4px);
      box-shadow: 0 10px 22px rgba(184, 18, 27, 0.14);
    }

    .card h4 {
      font-size: 1.12rem;
      margin-bottom: 6px;
      color: var(--black);
    }

    .card .desc {
      font-size: 0.9rem;
      color: var(--text-muted);
    }

    .card .price {
      margin-top: 12px;
      font-size: 1.2rem;
      font-weight: 800;
      color: var(--red-primary);
    }

    .pill {
      display: inline-block;
      margin-top: 10px;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 700;
      width: fit-content;
    }

    .pill-green { background: #e6f7ed; color: #0f7b3e; }
    .pill-gold  { background: #fff4d6; color: #9c6500; }
    .pill-gray  { background: #eeeeee; color: #666666; }

    /* Khối Tuyển dụng (tựa dạng trang tuyển dụng) */
    .recruit-banner {
      background: linear-gradient(135deg, var(--black) 0%, var(--red-dark) 100%);
      color: #fff;
      border-radius: 18px;
      padding: 36px 32px;
      border: 2px solid var(--gold);
    }

    .recruit-banner h3 {
      color: var(--gold);
      font-size: 1.65rem;
      text-transform: uppercase;
      margin-bottom: 10px;
    }

    .recruit-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 16px;
      margin-top: 20px;
    }

    .recruit-item {
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(245, 184, 0, 0.35);
      border-radius: 12px;
      padding: 16px;
    }

    .recruit-item h4 {
      color: var(--gold);
      margin-bottom: 6px;
    }

    /* Footer */
    footer {
      background: var(--black);
      color: #ddd;
      text-align: center;
      padding: 34px 20px;
      border-top: 4px solid var(--red-primary);
      margin-top: 30px;
    }

    footer h4 {
      color: var(--gold);
      font-size: 1.2rem;
      margin-bottom: 8px;
    }

    footer p {
      font-size: 0.92rem;
      margin: 4px 0;
    }

    @media (max-width: 768px) {
      .store-box {
        grid-template-columns: 1fr;
      }
      .hero h1 {
        font-size: 1.95rem;
      }
    }
  </style>
</head>
<body>

  <div class="topbar">
    <span>📍 15 Hoàng Văn Thụ, Phường An Đông, TP Huế</span>
    <span>📞 Hotline đặt bàn &amp; tuyển dụng: <strong>033.81.81.189</strong></span>
  </div>

  <header>
    <a href="/trang-chu" class="brand">
      <img src="/seouly-assets/logo" alt="Logo Mỳ Cay Seouly" />
      <div>
        <div class="brand-name">SEOULY AVDN</div>
        <div class="brand-sub">Mỳ Cay - Lẩu Thái - Lẩu Kim Chi</div>
      </div>
    </a>
    <nav>
      <a href="#gioi-thieu">Giới thiệu</a>
      <a href="#thuc-don">Thực đơn</a>
      <a href="#khuyen-mai">Khuyến mãi</a>
      <a href="#tuyen-dung">Tuyển dụng</a>
      <a href="/">Quản trị</a>
      <a href="/goimon.html" class="nav-cta">Gọi món ngay</a>
    </nav>
  </header>

  <section class="hero">
    <div class="hero-inner">
      <div class="hero-badge">Mỳ Cay 7 Cấp Độ Hàn Quốc</div>
      <h1>Hương Vị Chuẩn Cay Seouly</h1>
      <p>Đậm đà nước dùng kim chi, hải sản tươi ngon, không gian hiện đại tại 15 Hoàng Văn Thụ - TP Huế</p>
      <div class="hero-actions">
        <a href="/goimon.html" class="btn btn-red">Đặt món tại bàn</a>
        <a href="#thuc-don" class="btn btn-outline">Xem thực đơn</a>
      </div>
    </div>
  </section>

  <section class="section" id="gioi-thieu">
    <div class="section-head">
      <h2>Không gian quán Seouly</h2>
      <div class="line"></div>
    </div>
    <div class="store-box">
      <img src="/seouly-assets/store" alt="Cửa hàng Seouly 15 Hoàng Văn Thụ TP Huế" />
      <div class="store-info">
        <h3>Mỳ Cay - Lẩu Thái - Lẩu Kim Chi</h3>
        <p>Seouly mang đến trải nghiệm ẩm thực cay nồng từ cấp độ 0 đến cấp độ 7 cùng các món ăn vặt Hàn Quốc hấp dẫn như Tokbokki phô mai, Kimbap chiên và trà trái cây mát lạnh.</p>
        <ul class="store-meta">
          <li><strong>Địa chỉ:</strong> 15 Hoàng Văn Thụ, Phường An Đông, TP Huế</li>
          <li><strong>Hotline:</strong> 033.81.81.189</li>
          <li><strong>Cấp độ cay:</strong> Tùy chọn từ cấp 0 đến cấp 7</li>
        </ul>
        <a href="/goimon.html" class="btn btn-red">Bắt đầu gọi món</a>
      </div>
    </div>
  </section>

  <section class="section" id="thuc-don">
    <div class="section-head">
      <h2>Thực đơn nổi bật</h2>
      <div class="line"></div>
    </div>
    <div class="grid" id="menu-grid">
      <p>Đang tải thực đơn...</p>
    </div>
  </section>

  <section class="section" id="khuyen-mai">
    <div class="section-head">
      <h2>Combo &amp; Khuyến mãi</h2>
      <div class="line"></div>
    </div>
    <div class="grid" id="combo-grid" style="margin-bottom: 24px;"></div>
    <div class="grid" id="promo-grid"></div>
  </section>

  <section class="section" id="tuyen-dung">
    <div class="recruit-banner">
      <h3>Tuyển dụng nhân sự Seouly Huế</h3>
      <p>Gia nhập đội ngũ trẻ trung, năng động tại Mỳ Cay Seouly - 15 Hoàng Văn Thụ, Phường An Đông, TP Huế. Môi trường thân thiện, linh hoạt ca làm cho sinh viên.</p>
      <div class="recruit-grid">
        <div class="recruit-item">
          <h4>Nhân viên Phục vụ</h4>
          <p>Ca xoay linh hoạt (Full-time / Part-time), nhanh nhẹn, giao tiếp tốt.</p>
        </div>
        <div class="recruit-item">
          <h4>Nhân viên Thu ngân</h4>
          <p>Sử dụng hệ thống gọi món &amp; thanh toán tại quầy, cẩn thận, trung thực.</p>
        </div>
        <div class="recruit-item">
          <h4>Phụ bếp / Bếp chính</h4>
          <p>Chế biến mỳ cay, lẩu Thái, lẩu kim chi, đảm bảo vệ sinh an toàn thực phẩm.</p>
        </div>
      </div>
      <div style="margin-top: 22px;">
        <a href="tel:0338181189" class="btn btn-red">Liên hệ ứng tuyển: 033.81.81.189</a>
        <a href="/nhanvien.html" class="btn btn-outline" style="margin-left: 10px;">Cổng nhân viên</a>
      </div>
    </div>
  </section>

  <footer>
    <h4>SEOULY AVDN - MỲ CAY, LẨU THÁI, LẨU KIM CHI</h4>
    <p>📍 15 Hoàng Văn Thụ, Phường An Đông, TP Huế</p>
    <p>📞 Hotline: 033.81.81.189</p>
  </footer>

  <script>
    const vnd = (n) => Number(n || 0).toLocaleString('vi-VN') + 'đ';

    fetch('/api/products')
      .then((r) => r.json())
      .then((data) => {
        const list = data.items || [];
        document.getElementById('menu-grid').innerHTML = list.map((item) => `
          <div class="card">
            <div>
              <h4>🍜 ${item.name}</h4>
              <p class="desc">Tùy chọn cấp độ cay 0 - 7</p>
            </div>
            <div class="price">${vnd(item.price)}</div>
          </div>
        `).join('');
      });

    fetch('/api/combos')
      .then((r) => r.json())
      .then((list) => {
        document.getElementById('combo-grid').innerHTML = (list || []).map((c) => {
          const active = c.status === 'dang_ban';
          return `
            <div class="card" style="border-left-color: #f5b800;">
              <div>
                <h4>🔥 ${c.name}</h4>
                <span class="pill ${active ? 'pill-green' : 'pill-gray'}">
                  ${active ? 'Đang bán' : 'Ngừng bán'}
                </span>
              </div>
              <div class="price">${vnd(c.price)}</div>
            </div>
          `;
        }).join('');
      });

    fetch('/api/promotions')
      .then((r) => r.json())
      .then((list) => {
        document.getElementById('promo-grid').innerHTML = (list || []).map((p) => {
          const running = p.status === 'dang_chay';
          return `
            <div class="card" style="border-left-color: #141414;">
              <div>
                <h4>🎁 ${p.type}</h4>
                <p class="desc">${p.detail}</p>
              </div>
              <span class="pill ${running ? 'pill-green' : 'pill-gold'}">
                ${running ? 'Đang diễn ra' : 'Sắp diễn ra'}
              </span>
            </div>
          `;
        }).join('');
      });
  </script>
</body>
</html>
"""


@app.get("/trang-chu")
def seouly_homepage() -> Any:
    return Response(SEOULY_HOMEPAGE_HTML, mimetype="text/html; charset=utf-8")
@app.get("/dashboard")
def dashboard_page() -> Any:
    return send_from_directory(BASE_DIR, "dashboard.html")

app.view_functions["index"] = seouly_homepage
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)