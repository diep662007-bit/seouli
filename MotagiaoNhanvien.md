# Mô tả chi tiết giao diện: Nhân viên

> Hệ thống quản lý Mỳ cay Seouly. Dùng chung hệ thống thiết kế với các trang khác: đỏ cam `#E8452C` (màu nhận diện), vàng `#F5A623` (nhấn / cảnh báo nhẹ), xanh lá `#2BA84A` (trạng thái tốt), đỏ `#D93025` (cảnh báo nguy hiểm), font Be Vietnam Pro (hoặc Inter). Nút và chữ trên nền màu dùng đỏ cam đậm `#C93A22` để đủ độ tương phản. Đồng bộ dữ liệu qua `localStorage` (`seouly_state_v2`).

---

## 1. Phạm vi

**Có làm:** xem danh sách nhân viên, thêm nhân viên mới qua modal, chấm công vào/ra ca (+8h), cấu hình ma trận phân quyền RBAC và xem bảng lương tạm tính.

**Vai trò** (`Quản lý`, `Thu ngân`, `Bếp`, `Phục vụ`) và **Ca làm việc** (`Sáng`, `Chiều`, `Tối`) là các giá trị cố định, không có màn hình quản lý riêng.

---

## 2. Cấu trúc trang

Header có nút **+ Thêm nhân viên** ở góc phải và **3 tab** ngay bên dưới:

| Tab | Nội dung |
| --- | --- |
| **Danh sách & Chấm công** (mặc định) | Bảng hồ sơ nhân viên và nút Vào ca / Ra ca |
| **Phân quyền (RBAC)** | Ma trận bật/tắt quyền theo từng vai trò |
| **Bảng lương tạm tính** | Tính lương theo giờ công, đơn giá/giờ và thưởng |

Bố cục: sidebar trái (Tổng quan & Báo cáo, Gọi món & KDS, **Nhân viên**) + vùng nội dung bên phải.

---

## 3. Chi tiết các tab

- **Danh sách & Chấm công:** các cột Nhân viên, Vai trò, SĐT, Ca, Trạng thái (`Đang làm` xanh lá, `Đi trễ` vàng, `Nghỉ` đỏ), Giờ công, Chấm công (**Vào ca** đổi sang *Đang làm*; **Ra ca** đổi sang *Nghỉ* và cộng `+8h`).
- **Phân quyền (RBAC):** tick bật/tắt quyền `Tổng quan`, `POS`, `KDS`, `Nhân viên`, `Hoàn đơn`, `Xuất báo cáo` cho 4 vai trò; lưu tự động và báo `toast`.
- **Bảng lương tạm tính:** công thức `Tạm tính = (Lương/giờ × Giờ công) + Thưởng`; các cột Nhân viên, Lương/giờ, Giờ công, Thưởng, Tạm tính.

---

## 4. Form Thêm nhân viên (Modal)

| Trường | Kiểu | Ghi chú |
| --- | --- | --- |
| Họ tên | Ô nhập | Bắt buộc (trống báo lỗi `toast`) |
| Vai trò | Ô chọn | Quản lý / Thu ngân / Bếp / Phục vụ |
| Số điện thoại | Ô nhập | Mặc định `0900000000` nếu để trống |
| Ca | Ô chọn | Sáng / Chiều / Tối |
| Lương/giờ | Nhập số | Mặc định `26000` |

Bấm **Lưu** (đỏ cam) thêm nhân viên với trạng thái `Nghỉ`, `0h`, thưởng `0đ` và tự làm mới cả 3 tab.