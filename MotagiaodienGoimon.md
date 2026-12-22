# Mô tả chi tiết giao diện: Gọi món & Bếp

> Hệ thống quản lý Mỳ cay Seouly. Dùng chung hệ thống thiết kế với các trang khác: đỏ cam `#E8452C` (màu nhận diện), vàng `#F5A623` (nhấn / cảnh báo nhẹ), xanh lá `#2BA84A` (trạng thái tốt), đỏ `#D93025` (cảnh báo nguy hiểm), font Be Vietnam Pro (hoặc Inter). Nút và chữ trên nền màu dùng đỏ cam đậm `#C93A22` để đủ độ tương phản. Đồng bộ trực tiếp với `dashboard.html` qua `localStorage` (`seouly_state_v2`).

---

## 1. Phạm vi

**Có làm:** chọn món theo danh mục/tìm kiếm, chọn cấp độ cay 0–7 cho món Mỳ/Combo, quản lý giỏ hàng & ghi chú từng món, áp dụng khuyến mãi tự động/mã `SEOULY10`, tính tiền thối, gửi đơn sang màn hình bếp KDS, thanh toán và xem lịch sử đơn.

**Danh mục món & Cấp độ cay** (0–7) là các giá trị cố định, không có màn hình quản lý riêng.

---

## 2. Cấu trúc trang

Trang có **3 chế độ xem** chuyển đổi ở góc phải header:

| Chế độ | Nội dung |
| --- | --- |
| **POS** (mặc định) | Thực đơn chọn món bên trái + giỏ hàng & thanh toán bên phải |
| **Màn hình KDS** | Hàng chờ bếp theo trạng thái `Mới` -> `Đang làm` -> `Xong` |
| **Lịch sử đơn** | Danh sách tối đa 30 đơn đã thanh toán gần nhất |

Bố cục: sidebar trái (Tổng quan & Báo cáo, **Gọi món & KDS**, Nhân viên) + vùng nội dung bên phải.

---

## 3. Chế độ POS

### 3.1 Thực đơn (bên trái)
- Chip lọc danh mục (`Tất cả`, `Mỳ`, `Topping`, `Đồ uống`, `Món phụ`, `Combo`) và ô tìm món.
- Thẻ món hiển thị tên, danh mục, badge `Còn` (xanh lá) / `Hết` (đỏ), giá bán (đỏ cam đậm).
- Với món **Mỳ / Combo có mỳ**: hiện hàng nút chọn nhanh **Cấp 0 → Cấp 7**.
- Với món khác (Topping, Đồ uống, Món phụ): hiện nút **+ Thêm vào giỏ**.

### 3.2 Giỏ hàng & Thanh toán (bên phải)
- Chọn Kênh bán (`Tại quán`, `Mang đi`, `Giao hàng`), Bàn (`Bàn 01`–`Bàn 12`), phương thức thanh toán (`Tiền mặt`, `Chuyển khoản`, `QR`, `Thẻ`).
- Chỉnh số lượng `-`/`+` (về 0 tự xóa), ghi chú từng món (ví dụ: ít hành, không cay).
- Khuyến mãi tự động (giảm 5.000đ *Mỳ cay gà*, giảm 20% khung giờ vàng 14:00–16:00 T2–T6) và ô nhập mã `SEOULY10` (giảm thêm 10%).
- Khi chọn *Tiền mặt* hiện thêm ô **Tiền khách đưa** và tự tính **Tiền thối**.
- Hai nút hành động: **Gửi bếp (KDS)** và **Thanh toán** (lưu đơn, cập nhật sang `dashboard.html`).

---

## 4. Màn hình KDS & Lịch sử đơn

- **KDS:** lưới thẻ đơn gồm mã đơn/bàn, badge trạng thái (`Mới`, `Đang làm`, `Xong`), thời gian chờ (đỏ nếu >15 phút), danh sách món/cấp cay/ghi chú, nút **Bắt đầu làm** -> **Hoàn tất** và **Xóa**.
- **Lịch sử đơn:** bảng tối đa 30 đơn gần nhất gồm các cột `Mã`, `Thời gian`, `Kênh / Bàn`, `Thanh toán`, `Tổng tiền`.