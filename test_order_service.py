from decimal import Decimal
import pytest
from services.order_service import OrderService
from THUCJTHE import Product, SpiceLevel

class FakeRepo:
    def __init__(self, item):
        self.item = item

    def get_by_id(self, item_id):
        return self.item if item_id == self.item.id else None

@pytest.fixture
def service():
    product = Product(category_id=1, name="Mì cay", price=Decimal("59000"),
                      has_spice_level=True, id=1)
    spice = SpiceLevel(code="CAP_5", name="Cấp 5", surcharge=Decimal("5000"), id=2)
    return OrderService(FakeRepo(product), FakeRepo(spice))

def test_tinh_tien_co_phu_thu(service):
    item = service.create_order_item(1, quantity=2, spice_level_id=2)
    assert item["line_total"] == Decimal("128000")

def test_bat_buoc_chon_cap_do_cay(service):
    with pytest.raises(ValueError):
        service.create_order_item(1)

def test_so_luong_phai_lon_hon_0(service):
    with pytest.raises(ValueError):
        service.create_order_item(1, quantity=0, spice_level_id=2)