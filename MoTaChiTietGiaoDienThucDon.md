# 3. Thực đơn

> Dùng chung hệ thống thiết kế với các trang khác: đỏ cam `#E8452C` (màu nhận diện), vàng `#F5A623` (nhấn / cảnh báo nhẹ), font Be Vietnam Pro (hoặc Inter). Nút và chữ trên nền màu dùng đỏ cam đậm `#C93A22` để đủ độ tương phản. Header: tiêu đề trang.
>


## 3.1 Cấu trúc trang

Trang Thực đơn có **2 tab** ngay dưới header:

| Tab | Nội dung |
|---|---|
| **Món ăn** (mặc định) | Danh sách món + thêm/sửa món |
| **Combo & Khuyến mãi** | Bảng combo và bảng khuyến mãi theo món |

Bố cục: sidebar trái (Tổng quan, Bán hàng (POS), **Thực đơn**, Kho, Báo cáo) + vùng nội dung bên phải.

---

## 3.2 Tab "Món ăn"

### 3.2.1 Thanh công cụ (từ trái sang phải)
- Ô **Tìm món** (tìm theo tên)
- Bộ lọc **Danh mục**: Tất cả danh mục (mặc định) / Mỳ / Topping / Đồ uống / Món phụ / Combo
- Nút chính **+ Thêm món** (đỏ cam, nằm bên phải)

### 3.2.2 Danh sách món (dạng lưới thẻ)
Mỗi thẻ gồm:
- **Ảnh món** (khung 4:3 phía trên); góc trên bên phải là **badge trạng thái**
- **Tên món** (1 dòng, dài thì cắt bằng …)
- **Danh mục** (chữ nhỏ, xám)
- **Giá bán** (đậm, đỏ cam đậm), ví dụ `49.000đ`
- Công tắc **Đang bán** để đổi nhanh giữa đang bán và tạm hết
- Nút **Sửa**

Màu badge trạng thái:

| Trạng thái | Màu |
|---|---|
| Đang bán | Xanh lá |
| Tạm hết | Vàng |
| Ngừng bán | Xám |

### 3.2.3 Quy định về hình ảnh
- **Vị trí:** ở thẻ món (khung ảnh 4:3) và ở ô tải ảnh trong form thêm/sửa món.
- **Định dạng:** JPG hoặc PNG, tối đa 2MB, tỷ lệ 4:3.
- **Món chưa có ảnh:** hiện ảnh mặc định (ví dụ biểu tượng bát mỳ màu xám), không để ô trống.
- **Cách lưu:** database chỉ lưu **đường dẫn ảnh** trong cột `hinh_anh` (ví dụ `images/mon/my-cay-hai-san.jpg`), không lưu chính tấm ảnh.
- **Tên file:** nên đổi tên khi upload (thêm mã món hoặc thời gian) để tránh trùng.

### 3.2.4 Form Thêm/Sửa món
Mở khi bấm **+ Thêm món** hoặc **Sửa**. Tiêu đề: "Thêm món mới" / "Sửa món". Có nút **Đóng** ở góc trên.

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| Tên món | Ô nhập | Có | |
| Danh mục | Ô chọn | Có | 5 mục cố định |
| Giá bán (đ) | Nhập số | Có | Định dạng `49.000` |
| Giá vốn (đ) | Nhập số | Không | |
| Mô tả | Ô nhập nhiều dòng | Không | |
| Hình ảnh | Ô nhập file | Không | Có xem trước, theo quy định mục 3.2.3 |
| Trạng thái | 3 nút chọn | Có | Đang bán (mặc định) / Tạm hết / Ngừng bán |

- Cuối form: nút **Hủy** (viền xám) và **Lưu món** (đỏ cam).
- Nếu đóng form khi đã nhập dở thì hỏi xác nhận trước khi bỏ.

### 3.2.5 Trạng thái đặc biệt
- **Xóa món:** hiện hộp thoại xác nhận "Bạn có chắc muốn xóa?". (Làm sau: nếu món đã nằm trong đơn hàng thì đề nghị chuyển sang "Ngừng bán" thay vì xóa.)
- **Tìm/lọc không có kết quả:** hiện dòng chữ "Không tìm thấy món phù hợp".

---

## 3.3 Tab "Combo & Khuyến mãi"

Một trang gồm hai khối xếp dọc: **Combo** (trên) và **Khuyến mãi theo món** (dưới). Mỗi khối có tiêu đề và nút tạo mới bên phải.

### 3.3.1 Bảng Combo
Nút **+ Tạo combo**. Các cột:

| Cột | Ví dụ |
|---|---|
| Tên combo | Combo mỳ + trà |
| Thành phần | Mỳ cay hải sản, Trà đào cam sả |
| Giá combo | 65.000đ (đỏ cam đậm, đậm) |
| Giá gốc | 74.000đ (tổng giá lẻ các món) |
| Tiết kiệm | 9.000đ |
| Trạng thái | Đang bán / Ngừng bán |
| Thao tác | Nút Sửa |

Form tạo combo (làm sau): tên combo, chọn các món thành phần (mỳ + nước + topping), nhập giá combo; hệ thống tự tính giá gốc và số tiền tiết kiệm, cảnh báo nếu giá combo thấp hơn tổng giá vốn.

### 3.3.2 Bảng Khuyến mãi theo món
Nút **+ Tạo khuyến mãi**. Có 3 loại:

| Loại | Ý nghĩa | Ví dụ nội dung |
|---|---|---|
| **Khung giờ vàng** | Giảm giá trong khung giờ cố định | Giảm 20% · 14:00–16:00 · Thứ 2–Thứ 6 |
| **Mua 1 tặng 1** | Mua một món được tặng một món | Cuối tuần · tối đa 2 lượt mỗi đơn |
| **Giảm theo món** | Giảm % hoặc số tiền cho món | Giảm 5.000đ · đến 31/12 |