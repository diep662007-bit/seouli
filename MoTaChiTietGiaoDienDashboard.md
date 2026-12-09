# Mô tả chi tiết từng mục trong hệ thống quản lý Mỳ cay Seouly

## Hệ thống thiết kế

### Màu sắc

| Vai trò | Màu |
|---|---|
| Màu chính | Đỏ cam `#E8452C` |
| Nhấn phụ | Vàng `#F5A623` |
| Trạng thái tốt | Xanh lá `#2BA84A` |
| Cảnh báo | Cam `#F5A623` |
| Nguy hiểm | Đỏ `#D93025` |
| Chữ chính | `#1F2937` |
| Chữ phụ | `#6B7280` |
| Nền trang | `#F7F7F8` |

### Chữ

- Font: Inter hoặc Be Vietnam Pro (hỗ trợ tiếng Việt tốt)
- Số lớn: 28-32px, đậm
- Tiêu đề thẻ: 16px, đậm
- Nhãn: 13px

### Định dạng số

- Dấu chấm ngăn nghìn, đơn vị `đ` (hoặc `₫`)
- Rút gọn `1,2tr` ở trục biểu đồ

---

## 1. Dashboard (Tổng quan)

### Bố cục tổng thể

![Bố cục tổng thể của Dashboard](images/bo-cuc-dashboard.png)

### Header của trang

| Thành phần | Chi tiết |
|---|---|
| Tiêu đề | "Tổng quan" + dòng phụ "Cập nhật lúc 14:32" |
| Bộ lọc ngày | Dropdown: Hôm nay (mặc định), Hôm qua, 7 ngày, 30 ngày, Tùy chọn |
| Tài khoản | Avatar, tên, vai trò, menu: Hồ sơ, Đăng xuất |

---

### Hàng 1: 5 thẻ số liệu

#### Cấu trúc chung của mỗi thẻ

- Góc trên trái: nhãn (chữ nhỏ, xám, 13-14px)
- Góc trên phải: icon trong ô tròn/vuông bo góc có màu nền nhạt
- Giữa: con số lớn (28-32px, đậm)
- Dưới cùng: dòng phụ nhỏ (12-13px)
- Hover: thẻ nổi nhẹ lên, con trỏ dạng bấm được
- Bấm vào thẻ: chuyển tới trang chi tiết tương ứng

#### Thẻ 1: Doanh thu hôm nay

- Số lớn: ví dụ `4.850.000 đ`
- Dòng phụ: tổng tiền đã thanh toán trong ngày
- Icon: tiền/ví, màu xanh lá
- Bấm vào: trang Báo cáo doanh thu

#### Thẻ 2: Số đơn hôm nay

- Số lớn: ví dụ `62 đơn`
- Icon: hóa đơn, màu xanh dương
- Bấm vào: danh sách Đơn hàng (đã lọc hôm nay)

#### Thẻ 3: Bàn đang có khách

- Số lớn: ví dụ `7 / 12 bàn`
- Dòng phụ: thanh tiến trình nhỏ hiển thị tỷ lệ lấp đầy (ví dụ: 58%)
- Icon: bàn/ghế, màu cam
- Quy tắc màu thanh:
  - Dưới 50%: xanh lá
  - 50-80%: cam
  - Trên 80%: đỏ (gần đầy)
- Bấm vào: Sơ đồ bàn

#### Thẻ 4: Đơn đang chờ bếp

- Số lớn: ví dụ `5 đơn`
- Dòng phụ: Chờ lâu nhất: 12 phút
- Icon: nồi/bếp, màu vàng
- Quy tắc: nếu có đơn chờ trên 15 phút thì số và dòng phụ chuyển sang màu đỏ
- Bấm vào: màn hình bếp

#### Thẻ 5: Lợi nhuận ước tính

- Số lớn: ví dụ `1.920.000 đ`
- Icon: biểu đồ đi lên, màu tím
- Có icon (i) hiện tooltip: "Doanh thu trừ giá vốn món bán, chưa gồm chi phí cố định"
- Bấm vào: Báo cáo lợi nhuận

#### Các trạng thái cần thiết kế

- **Đang tải:** khung xám nhấp nháy (skeleton) thay cho số
- **Không có dữ liệu:** hiện `0` và chữ xám, không để trống
- **Lỗi tải:** icon cảnh báo nhỏ + nút "Thử lại"

---

### Hàng 2: Biểu đồ doanh thu (7 ngày / 30 ngày)

#### Khung biểu đồ

- Tiêu đề: "Doanh thu"
- Bên phải tiêu đề: nhóm nút chuyển đổi (segmented control) `7 ngày | 30 ngày`, mặc định 7 ngày
- Dưới tiêu đề: tổng doanh thu cả kỳ (số lớn vừa) và so sánh với kỳ trước (▲ 12%)
- Loại biểu đồ: cột (bar) cho 7 ngày, đường (line) hoặc cột mảnh cho 30 ngày

#### Chi tiết kĩ thuật

- Trục X: ngày (`T2 02/12`; với 30 ngày chỉ hiện cách 3-5 ngày một nhãn)
- Trục Y: tiền, rút gọn (`1tr`, `2tr`, `3tr`), có đường lưới ngang mờ
- Tooltip khi rê chuột: ngày, doanh thu, số đơn
- Làm nổi bật: cột của ngày hôm nay có màu đậm (đỏ cam Seouly), các ngày khác màu nhạt hơn
- Tùy chọn: đường đứt nét thể hiện doanh thu trung bình
- Trạng thái trống: icon biểu đồ + chữ "Chưa có dữ liệu trong kỳ này"

#### Tỷ lệ kênh bán

- Loại biểu đồ: donut (vòng tròn rỗng giữa)
- 3 phần: Tại quán, Mang đi, Giao hàng
- Giữa vòng tròn: tổng số đơn hoặc tổng doanh thu
- Chú giải bên dưới, mỗi dòng gồm: chấm màu, tên kênh, số đơn, phần trăm
- Rê chuột vào từng phần: phần đó nở ra nhẹ, tooltip hiện doanh thu của kênh
- Có thể thêm nút chuyển "Theo đơn / Theo doanh thu"

| Kênh | Màu gợi ý | Ví dụ |
|---|---|---|
| Tại quán | Đỏ cam | 38 đơn · 61% |
| Mang đi | Vàng | 14 đơn · 23% |
| Giao hàng | Xanh dương | 10 đơn · 16% |

---

### Hàng 3: Top 5 món bán chạy và bán chậm

#### Hai thẻ đặt cạnh nhau, cùng cấu trúc

- Tiêu đề: "Top 5 bán chạy" (icon lửa, tông xanh lá/đỏ) và "Top 5 bán chậm" (icon xuống, tông xám/cam)
- Dropdown nhỏ góc phải: Hôm nay / 7 ngày / 30 ngày

#### Mỗi dòng trong danh sách gồm

1. Số thứ hạng (1-5), 1-3 có huy hiệu nổi bật
2. Ảnh món (thumbnail vuông 40-48px, bo góc)
3. Tên món (đậm) + danh mục nhỏ bên dưới (ví dụ "Mỳ cay · Cấp 3")
4. Thanh ngang thể hiện số lượng so với món đứng đầu
5. Bên phải: số lượng bán (ví dụ: 128 phần) và doanh thu (chữ nhỏ)
