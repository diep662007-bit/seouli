from product_repository import ProductRepository
from spice_level_repository import SpiceLevelRepository
from THUCJTHE import Product, SpiceLevel


def main() -> None:
    spice_repo = SpiceLevelRepository()
    product_repo = ProductRepository()

    # 1. Thêm cấp độ cay
    cap_0 = spice_repo.add(SpiceLevel(code="CAP_0", name="Cấp 0 - Không cay"))
    cap_5 = spice_repo.add(
        SpiceLevel(code="CAP_5", name="Cấp 5 - Rất cay", surcharge=5_000)
    )

    # 2. Thêm món ăn
    mi_hai_san = product_repo.add(
        Product(
            category_id=1,
            name="Mì cay hải sản",
            price=59_000,
            has_spice_level=True,
        )
    )
    tra_dao = product_repo.add(
        Product(category_id=2, name="Trà đào", price=25_000)
    )

    # 3. Kiểm tra lồng ghép truy vấn & tính đơn giá
    chon_cay = spice_repo.get_by_code("CAP_5")
    mon_chon = product_repo.get_by_id(mi_hai_san.id)
    assert chon_cay is not None and mon_chon is not None

    print("Tất cả cấp độ cay:", spice_repo.get_all())
    print("Tìm món 'mì':", product_repo.search_by_name("mì"))
    print("Món theo danh mục 2:", product_repo.get_by_category(2))
    print("Đơn giá mì cay cấp 5:", mon_chon.unit_price(chon_cay))

    # 4. Kiểm tra cập nhật trạng thái và xóa
    tra_dao.mark_out_of_stock()
    product_repo.update(tra_dao)
    print("Món còn bán:", product_repo.get_all(only_available=True))

    assert spice_repo.delete(cap_0.id) is True
    assert cap_5.id is not None
    print("Còn lại sau khi xóa CAP_0:", spice_repo.get_all())


if __name__ == "__main__":
    main()