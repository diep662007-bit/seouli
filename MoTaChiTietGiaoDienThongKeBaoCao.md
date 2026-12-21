# 5. Báo cáo và Thống kê

> Hệ thống quản lý Mỳ cay Seouly. Dùng chung hệ thống thiết kế với trang Tổng quan và Thực đơn: đỏ cam `#E8452C`, vàng `#F5A623`, font Be Vietnam Pro (hoặc Inter). Nút và chữ trên nền màu dùng đỏ cam đậm `#C93A22`. Header: tiêu đề trang + tài khoản.

---

## 1. Phạm vi

**Có làm:** báo cáo doanh thu, món ăn, hóa đơn, khuyến mãi theo món; lọc thời gian và kênh bán; so sánh kỳ trước; xuất Excel/PDF.

---

## 2. Cấu trúc trang

Sidebar trái (mục **Báo cáo** đang chọn) + vùng nội dung bên phải. Từ trên xuống:

1. Header
2. Thanh bộ lọc (dùng chung cho mọi tab)
3. 4 tab: **Doanh thu** (mặc định) / **Món ăn** / **Hóa đơn** / **Khuyến mãi**
4. Nội dung tab

---

## 3. Thanh bộ lọc

Từ trái sang phải:

| Thành phần | Kiểu | Giá trị |
|---|---|---|
| Khoảng thời gian | Nhóm nút chọn | Hôm nay / 7 ngày (mặc định) / 30 ngày / Tháng này / Năm nay / Tùy chọn |
| Từ ngày, Đến ngày | Ô chọn ngày | Chỉ hiện khi chọn "Tùy chọn" |
| Kênh bán | Ô chọn | Tất cả (mặc định) / Tại quán / Mang đi |
| So sánh kỳ trước | Công tắc | Tắt (mặc định) |
| Xuất file | Nút viền xám, bên phải | Excel (.xlsx) / PDF |

- **Kỳ trước** là khoảng có cùng số ngày, liền ngay trước khoảng đang chọn.
- **Xuất file** lấy đúng tab đang mở và bộ lọc đang chọn. Tên file ví dụ: `bao-cao-doanh-thu_15-12_21-12.xlsx`.

---

## 4. Tab "Doanh thu"

### Thẻ số liệu (4 thẻ một hàng)

| Thẻ | Cách tính |
|---|---|
| Doanh thu | Tổng tiền thực thu của đơn đã thanh toán |
| Số đơn | Số đơn đã thanh toán |
| Trung bình mỗi đơn | Doanh thu / số đơn |
| Lợi nhuận gộp | Doanh thu − tổng giá vốn |

Khi bật so sánh, mỗi thẻ thêm một dòng như `▲ 12% so với kỳ trước` (tăng: xanh lá, giảm: đỏ). Nếu kỳ trước bằng 0 thì hiện `—`.

### Biểu đồ
- **Doanh thu theo thời gian** (biểu đồ cột, rộng 2/3): có nút chọn nhóm theo Ngày / Tuần / Tháng / Năm. Khi so sánh, thêm cột xám cho kỳ trước.
- **Phương thức thanh toán** (biểu đồ tròn, rộng 1/3): tiền mặt, chuyển khoản, QR, thẻ.
- **Kênh bán** (thanh ngang, dưới biểu đồ tròn): tại quán, mang đi.

### Bảng chi tiết
Thời gian | Số đơn | Doanh thu | Giá vốn | Lợi nhuận. Có dòng **Tổng cộng** ở cuối.

---

## 5. Tab "Món ăn"

- **Thanh công cụ:** ô tìm món, lọc danh mục.
- **Biểu đồ:** Top 5 bán chạy và Top 5 bán chậm (thanh ngang, đặt cạnh nhau).
- **Bảng:** Tên món | Danh mục | Số lượng bán | Doanh thu | Lợi nhuận | Tỷ trọng doanh thu (%).
- Bấm tiêu đề cột để sắp xếp. Mặc định: số lượng bán giảm dần.
- Mỗi trang 10 dòng.

---

## 6. Tab "Hóa đơn"

- **Thanh công cụ:** ô tìm theo mã hóa đơn.
- **Bảng:** Mã HĐ | Thời gian | Kênh bán | Thanh toán | Tổng tiền | Nút **Xem**. Mới nhất ở trên, 10 dòng mỗi trang.
- **Hộp thoại chi tiết:** mã, thời gian, bàn (nếu tại quán), danh sách món (số lượng, đơn giá, thành tiền), giảm giá, tổng tiền, nút **In hóa đơn** và **Đóng**.
- Chỉ xem, không sửa hoặc xóa hóa đơn.

---

## 7. Tab "Khuyến mãi"

- **Thẻ số liệu:** Số đơn có khuyến mãi, Tổng tiền đã giảm, Doanh thu từ đơn có khuyến mãi.
- **Bảng:** Chương trình | Loại (Khung giờ vàng / Mua 1 tặng 1 / Giảm theo món) | Số lượt dùng | Tiền đã giảm | Doanh thu mang lại | Trạng thái.
- Với Mua 1 tặng 1, tiền đã giảm là giá của món được tặng.

---

## 8. Trạng thái đặc biệt

- **Đang tải:** khung xám giữ chỗ cho thẻ, biểu đồ, bảng.
- **Không có dữ liệu:** "Chưa có đơn hàng trong khoảng thời gian này"; nút Xuất file bị mờ.
- **Từ ngày sau đến ngày:** báo lỗi ngay dưới ô chọn ngày.
- **Tìm không thấy:** "Không tìm thấy kết quả phù hợp".

---

## 9. Quy tắc dùng chung

- Tiền định dạng `49.000đ`, số và tiền căn phải trong bảng.
- Ngày định dạng `21/12/2026`.
- Chỉ tính đơn **Đã thanh toán**; đơn **Đã hủy** không tính.