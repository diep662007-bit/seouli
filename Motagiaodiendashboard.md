# Mô tả chi tiết giao diện: Tổng quan & Báo cáo

> Hệ thống quản lý Mỳ cay Seouly. Dùng chung hệ thống thiết kế với các trang khác: đỏ cam `#E8452C` (màu nhận diện), vàng `#F5A623` (nhấn / cảnh báo nhẹ), xanh lá `#2BA84A` (trạng thái tốt), đỏ `#D93025` (cảnh báo nguy hiểm), font Be Vietnam Pro (hoặc Inter). Nút và chữ trên nền màu dùng đỏ cam đậm `#C93A22` để đủ độ tương phản. Đồng bộ dữ liệu qua `localStorage` (`seouly_state_v2`).

---

## 1. Phạm vi

**Có làm:** 5 thẻ KPI (doanh thu, số đơn, bàn có khách, đơn chờ bếp, lợi nhuận gộp), biểu đồ doanh thu theo ngày, biểu đồ kênh bán, bảng xếp hạng Top 5 bán chạy / bán chậm, bảng thống kê món ăn, danh sách hóa đơn kèm modal chi tiết, thống kê khuyến mãi, lọc thời gian/kênh, xuất CSV/Excel và in/PDF.

**Kênh bán & Danh mục** là các giá trị cố định (kênh: Tại quán, Mang đi, Giao hàng; danh mục: Mỳ, Topping, Đồ uống, Món phụ, Combo), không có màn hình quản lý riêng.

---

## 2. Cấu trúc trang

Trang có **5 thẻ KPI** ở trên cùng và **4 tab** ngay bên dưới:

| Tab | Nội dung |
| --- | --- |
| **Tổng quan & Doanh thu** (mặc định) | Biểu đồ doanh thu theo ngày, biểu đồ kênh bán, Top 5 bán chạy / bán chậm |
| **Món ăn** | Biểu đồ cột ngang Top 5 và bảng chi tiết lợi nhuận gộp từng món |
| **Hóa đơn** | Tìm kiếm hóa đơn, bảng danh sách và modal xem chi tiết |
| **Khuyến mãi** | 3 KPI nhỏ và bảng hiệu quả các chương trình khuyến mãi |

Bố cục: sidebar trái (**Tổng quan & Báo cáo**, Gọi món & KDS, Nhân viên) + vùng nội dung bên phải.

---

## 3. Thanh công cụ & 5 thẻ KPI

- **Topbar:** thời điểm cập nhật/kỳ xem, bộ lọc thời gian (Hôm nay, 7 ngày, 30 ngày, Tháng này, Tùy chọn), lọc Kênh bán, checkbox So sánh kỳ trước, nút Xuất CSV/Excel, In / PDF, Đặt lại mẫu.
- **5 thẻ KPI:**

| Thẻ KPI | Nội dung hiển thị | Ghi chú |
| --- | --- | --- |
| **Doanh thu** | Tổng doanh thu đã thanh toán + trung bình/đơn + % so với kỳ trước | Bấm chuyển sang `goimon.html` |
| **Số đơn** | Tổng số đơn đã thanh toán + % so với kỳ trước | Bấm chuyển sang `goimon.html` |
| **Bàn có khách** | Tỷ lệ `bàn đang dùng / tổng bàn`, % lấp đầy và thanh tiến độ | Xanh lá (<50%), vàng (50–80%), đỏ (>80%) |
| **Đơn chờ bếp** | Số đơn đang chờ trong KDS + thời gian chờ lâu nhất (phút) | Chữ đỏ cảnh báo khi chờ quá 15 phút |
| **Lợi nhuận gộp** | Tổng doanh thu trừ giá vốn món + % so với kỳ trước | Giữ tại `dashboard.html` |

---

## 4. Chi tiết các tab

- **Tổng quan & Doanh thu:** biểu đồ cột so sánh kỳ này (đỏ cam) / kỳ trước (xám nhạt) ở cột trái; biểu đồ vành khuyên kênh bán (`Theo đơn` / `Theo doanh thu`) và tổng hợp phương thức thanh toán (`Tiền mặt`, `Chuyển khoản`, `QR`, `Thẻ`) ở cột phải; 2 cột Top 5 bán chạy & bán chậm ở phía dưới.
- **Món ăn:** tìm tên món, lọc danh mục, sắp xếp (`Số lượng` / `Doanh thu` / `Lợi nhuận gộp`); bảng gồm Món, Danh mục, SL bán, Doanh thu, Giá vốn, Lợi nhuận gộp, Tỷ trọng.
- **Hóa đơn:** tìm theo mã HĐ hoặc số bàn; bảng tối đa 60 đơn; bấm **Xem** mở modal danh sách món, cấp cay, giảm giá, tạm tính và tổng cộng.
- **Khuyến mãi:** 3 thẻ KPI nhỏ (`Đơn có khuyến mãi`, `Tổng tiền đã giảm`, `Doanh thu từ đơn KM`) và bảng hiệu quả từng chương trình (trạng thái `Đang chạy`).