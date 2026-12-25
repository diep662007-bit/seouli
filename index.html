from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from exceptions import DuplicateEntityError, EntityNotFoundError, InvalidEntityError
from product_repository import ProductRepository
from spice_level_repository import SpiceLevelRepository
from THUCJTHE import Product, ProductStatus, SpiceLevel

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="Seouly Noodle API")

product_repo = ProductRepository()
spice_repo = SpiceLevelRepository()


def _seed_sample_data() -> None:
    """Khởi tạo dữ liệu mẫu nếu repository đang trống."""
    if not spice_repo.get_all():
        spice_repo.add(SpiceLevel(id=1, code="CAP_0", name="Cấp 0 - Không cay", surcharge=Decimal("0")))
        spice_repo.add(SpiceLevel(id=2, code="CAP_3", name="Cấp 3 - Cay vừa", surcharge=Decimal("3000")))
        spice_repo.add(SpiceLevel(id=3, code="CAP_5", name="Cấp 5 - Rất cay", surcharge=Decimal("5000")))

    if not product_repo.get_all():
        product_repo.add(
            Product(
                id=1,
                category_id=1,
                name="Mì cay hải sản",
                price=Decimal("59000"),
                has_spice_level=True,
                status=ProductStatus.AVAILABLE,
            )
        )
        product_repo.add(
            Product(
                id=2,
                category_id=1,
                name="Mì cay bò Mỹ",
                price=Decimal("65000"),
                has_spice_level=True,
                status=ProductStatus.AVAILABLE,
            )
        )
        product_repo.add(
            Product(
                id=3,
                category_id=2,
                name="Trà đào",
                price=Decimal("25000"),
                has_spice_level=False,
                status=ProductStatus.AVAILABLE,
            )
        )


@app.on_event("startup")
def on_startup() -> None:
    _seed_sample_data()


@app.exception_handler(EntityNotFoundError)
async def handle_not_found(_: Request, exc: EntityNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(DuplicateEntityError)
async def handle_duplicate(_: Request, exc: DuplicateEntityError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(InvalidEntityError)
async def handle_invalid_entity(_: Request, exc: InvalidEntityError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


def _serialize_product(p: Product) -> Dict[str, Any]:
    return {
        "id": p.id,
        "category_id": p.category_id,
        "name": p.name,
        "price": float(p.price),
        "has_spice_level": p.has_spice_level,
        "status": p.status.value,
    }


def _serialize_spice(s: SpiceLevel) -> Dict[str, Any]:
    return {
        "id": s.id,
        "code": s.code,
        "name": s.name,
        "surcharge": float(s.surcharge),
        "description": s.description,
    }


@app.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/products")
def list_products(only_available: bool = False) -> List[Dict[str, Any]]:
    items = product_repo.get_all(only_available=only_available)
    return [_serialize_product(p) for p in items]


@app.get("/api/products/{product_id}")
def get_product(product_id: int) -> Dict[str, Any]:
    product = product_repo.get_by_id(product_id)
    if product is None:
        raise EntityNotFoundError(f"Không tìm thấy món ăn với id={product_id}.")
    return _serialize_product(product)


@app.get("/api/spice-levels")
def list_spice_levels() -> List[Dict[str, Any]]:
    return [_serialize_spice(s) for s in spice_repo.get_all()]


@app.post("/api/price-preview")
def preview_price(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Tính đơn giá xem trước theo món + cấp độ cay + số lượng."""
    try:
        product_id = int(payload["product_id"])
        quantity = int(payload.get("quantity", 1))
        spice_id: Optional[int] = (
            int(payload["spice_level_id"]) if payload.get("spice_level_id") not in (None, "") else None
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Dữ liệu gửi lên không hợp lệ.") from exc

    if quantity <= 0:
        raise InvalidEntityError("Số lượng phải lớn hơn 0.")

    product = product_repo.get_by_id(product_id)
    if product is None:
        raise EntityNotFoundError(f"Không tìm thấy món ăn với id={product_id}.")

    spice: Optional[SpiceLevel] = None
    if spice_id is not None:
        spice = spice_repo.get_by_id(spice_id)
        if spice is None:
            raise EntityNotFoundError(f"Không tìm thấy cấp độ cay với id={spice_id}.")

    try:
        unit = product.unit_price(spice)
    except ValueError as exc:
        raise InvalidEntityError(str(exc)) from exc

    return {
        "product": product.name,
        "spice_level": spice.name if spice else None,
        "quantity": quantity,
        "unit_price": float(unit),
        "total_price": float(unit * quantity),
    }