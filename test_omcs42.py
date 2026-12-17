from order import Order, OrderStatus
from order_repository import OrderRepository
from table import Table
from table_repository import TableRepository
from user import User
from user_repository import UserRepository


def main() -> None:
    table_repo = TableRepository()
    user_repo = UserRepository()
    order_repo = OrderRepository()

    ban_1 = table_repo.add(Table(id=1, name="Bàn 01", capacity=4))
    nhan_vien = user_repo.add(
        User(
            id=1,
            username="nhanvien01",
            full_name="Nhân Viên 01",
            password_hash="hashed_pw_123",
        )
    )

    assert table_repo.get_by_id(ban_1.id) is not None
    assert user_repo.get_by_username("nhanvien01") is not None

    don_1 = order_repo.add(
        Order(
            id=1,
            table_id=ban_1.id,
            user_id=nhan_vien.id,
            status=OrderStatus.PENDING,
        )
    )

    print("Tất cả bàn:", table_repo.get_all())
    print("Tất cả người dùng:", user_repo.get_all())
    print("Đơn theo bàn:", order_repo.get_by_table_id(ban_1.id))
    print("Đơn theo nhân viên:", order_repo.get_by_user_id(nhan_vien.id))
    print("Đơn đang chờ:", order_repo.get_by_status(OrderStatus.PENDING))

    don_1.status = OrderStatus.PAID
    order_repo.update(don_1)
    print("Đơn sau cập nhật:", order_repo.get_by_id(don_1.id))

    assert order_repo.delete(don_1.id) is True
    print("Số đơn còn lại:", len(order_repo.get_all()))


if __name__ == "__main__":
    main()