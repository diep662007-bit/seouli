# Mô tả chi tiết giao diện: Quản lý bàn

> Hệ thống quản lý Mỳ cay Seouly. Dùng chung hệ thống thiết kế với trang Tổng quan và Thực đơn: đỏ cam `#E8452C` (màu nhận diện), vàng `#F5A623` (nhấn / cảnh báo nhẹ), font Be Vietnam Pro (hoặc Inter). Nút và chữ trên nền màu dùng đỏ cam đậm `#C93A22` để đủ độ tương phản. Header: tiêu đề trang + tài khoản (không có chọn chi nhánh, không có chuông thông báo).

---

## 1. Phạm vi

**Có làm:** sơ đồ bàn theo khu vực, màu theo trạng thái, thông tin bàn, thao tác mở/chuyển/gộp/tách bàn, đặt bàn, lịch đặt bàn theo ngày, chế độ chỉnh sơ đồ (kéo-thả để sắp xếp vị trí bàn).

**Khu vực** (tầng 1, tầng 2, ngoài trời) là 3 giá trị cố định, nhập sẵn vào database, không có màn hình quản lý riêng (giống danh mục ở Thực đơn).

---

## 2. Cấu trúc trang

Trang Quản lý bàn có **2 tab** ngay dưới header:

| Tab | Nội dung |
|---|---|
| **Sơ đồ bàn** (mặc định) | Sơ đồ bàn theo khu vực + thao tác với bàn |
| **Đặt bàn** | Danh sách đặt bàn + lịch đặt bàn theo ngày |

Bố cục: sidebar trái (Tổng quan, Bán hàng (POS), Thực đơn, **Quản lý bàn**, Kho, Báo cáo) + vùng nội dung bên phải.

---

## 3. Tab "Sơ đồ bàn"

### 3.1 Thanh công cụ
Từ trái sang phải:
- **Chọn khu vực** dạng 3 nút phân đoạn: Tầng 1 (mặc định) / Tầng 2 / Ngoài trời
- **Chú thích màu** (4 chấm màu kèm tên trạng thái, kèm số lượng bàn mỗi trạng thái, ví dụ "Trống 5")
- Nút phụ **Chỉnh sơ đồ** (viền xám, bên phải)
- Nút chính **+ Mở bàn** (đỏ cam, ngoài cùng bên phải)

### 3.2 Màu theo trạng thái bàn

| Trạng thái | Màu | Ghi chú |
|---|---|---|
| Trống | xanh lá nhạt, viền xanh lá | Sẵn sàng đón khách |
| Có khách | đỏ cam | Đang dùng bữa, có đơn |
| Chờ thanh toán | vàng | Khách đã yêu cầu tính tiền |
| Đã đặt | xanh dương nhạt | Có khách đặt trước sắp đến |

Không chỉ dựa vào màu: mỗi thẻ bàn có thêm chữ trạng thái nhỏ hoặc biểu tượng để người khó phân biệt màu vẫn đọc được.

### 3.3 Sơ đồ (dạng lưới thẻ bàn)
Vùng sơ đồ là khung nền sáng có lưới mờ, mỗi bàn là một thẻ vuông bo góc. Mỗi thẻ gồm:
- **Số bàn** (chữ to, đậm), ví dụ `B05`
- **Số chỗ** kèm biểu tượng người, ví dụ `4 chỗ`
- **Thời gian khách ngồi** (chỉ khi Có khách / Chờ thanh toán), ví dụ `42 phút`; tự tăng theo thời gian; quá 90 phút chuyển chữ sang đỏ để nhắc nhẹ
- **Tổng tiền hiện tại** (chỉ khi có đơn), ví dụ `286.000đ`, đậm
- Bàn **Đã đặt**: thay vào đó hiện **giờ khách đến** và tên khách, ví dụ `18:30 · Chị Lan`
- Bàn **Trống**: chỉ hiện số bàn và số chỗ

Bấm vào thẻ bàn mở **ngăn chi tiết bên phải** (mục 3.5).

### 3.4 Kéo-thả
Kéo-thả có 2 chế độ để tránh thao tác nhầm lúc đang đông khách:

**a) Chế độ chỉnh sơ đồ (bật bằng nút "Chỉnh sơ đồ")**
- Các thẻ bàn có viền nét đứt và biểu tượng tay nắm; kéo để đổi vị trí trên khung sơ đồ, tự hít vào lưới.
- Có nút **+ Thêm bàn** (nhập số bàn, số chỗ), **Sửa**, **Xóa** trên từng thẻ.
- Cuối thanh công cụ: **Hủy** (viền xám) và **Lưu sơ đồ** (đỏ cam).
- Không cho xóa bàn đang có khách hoặc đã đặt.

**b) Chế độ vận hành (mặc định)**
- Không kéo để đổi vị trí.
- Có thể kéo thẻ bàn **Có khách** thả lên bàn **Trống** để chuyển bàn, hoặc thả lên bàn **Có khách** khác để gộp bàn. Sau khi thả luôn hiện hộp thoại xác nhận.
- Mọi thao tác kéo-thả đều có nút bấm tương đương trong ngăn chi tiết (mục 3.5) để dùng trên điện thoại/máy tính bảng và cho người không quen kéo.

### 3.5 Ngăn chi tiết bàn (trượt từ bên phải)
Tiêu đề: `Bàn B05 · Tầng 1`, kèm badge trạng thái. Nút **Đóng** ở góc trên.

Nội dung:
- Số chỗ, thời gian khách ngồi, giờ mở bàn
- Danh sách món đang gọi (tên, số lượng, thành tiền) và **Tổng tiền hiện tại**
- Nút **Xem đơn / Thêm món** (đưa sang POS với bàn này đã chọn)

Nút thao tác thay đổi theo trạng thái:

| Trạng thái bàn | Nút hiển thị |
|---|---|
| Trống | **Mở bàn** (chính), **Đặt bàn** (phụ) |
| Có khách | **Chuyển bàn**, **Gộp bàn**, **Tách bàn**, **Thanh toán** (chính) |
| Chờ thanh toán | **Thanh toán** (chính), **Chuyển bàn** |
| Đã đặt | **Khách đã đến / Mở bàn** (chính), **Hủy đặt**, **Xem thông tin đặt** |

### 3.6 Các thao tác

**Mở bàn**
- Hộp thoại nhỏ: chọn bàn trống (hoặc đã chọn sẵn), nhập **số khách** (không bắt buộc), nút **Hủy** / **Mở bàn**.
- Sau khi mở: bàn chuyển Có khách, bắt đầu tính giờ, đồng thời tạo đơn trống gắn với bàn để POS thêm món.
- Bàn Đã đặt khi khách đến: bấm "Khách đã đến" sẽ mở bàn và tự điền số khách từ phiếu đặt, phiếu đặt chuyển sang "Đã đến".

**Chuyển bàn**
- Chọn bàn đích (chỉ liệt kê bàn **Trống**, nhóm theo khu vực).
- Toàn bộ đơn và thời gian ngồi giữ nguyên, bàn cũ về Trống.
- Hộp thoại xác nhận: "Chuyển B05 sang B12?".

**Gộp bàn**
- Chọn một hoặc nhiều bàn **Có khách** khác để gộp vào bàn hiện tại (bàn chính).
- Các đơn được cộng chung vào đơn của bàn chính; các bàn còn lại về Trống.
- Thẻ bàn chính hiện nhãn nhỏ `Gộp B05+B06`.
- Hộp thoại xác nhận có hiện tổng tiền sau khi gộp.

**Tách bàn**
- Chỉ dùng cho bàn đã gộp hoặc khi khách muốn trả tiền riêng.
- Hộp thoại có 2 cột: "Giữ ở bàn cũ" và "Tách sang bàn mới". Bấm từng món để chuyển qua lại (món nhiều số lượng thì chọn số lượng cần tách).
- Chọn bàn đích (bàn Trống). Bàn đích chuyển thành Có khách với phần món vừa tách.
- Nút **Hủy** và **Tách bàn**; không cho lưu khi một bên không còn món nào.

### 3.7 Trạng thái đặc biệt
- **Khu vực chưa có bàn:** hình minh họa + dòng "Khu vực này chưa có bàn" + nút "Thêm bàn đầu tiên" (chuyển sang chế độ chỉnh sơ đồ).
- **Không có bàn trống khi chuyển bàn:** hiện dòng "Hiện không còn bàn trống".
- **Đóng chế độ chỉnh sơ đồ khi đã kéo dở:** hỏi xác nhận trước khi bỏ thay đổi.
- **Bàn Đã đặt sắp đến giờ (trong 30 phút):** viền thẻ chuyển vàng nhấp nháy nhẹ để nhân viên chú ý giữ bàn.

---

## 4. Tab "Đặt bàn"

### 4.1 Thanh công cụ
Từ trái sang phải:
- **Bộ chọn ngày:** nút ‹ ngày trước, ô ngày (mặc định Hôm nay), nút › ngày sau, nút **Hôm nay**
- Chuyển kiểu xem: **Danh sách** (mặc định) / **Lịch ngày**
- Ô **Tìm** (theo tên hoặc SĐT)
- Bộ lọc **Trạng thái:** Tất cả / Chờ / Đã đến / Hủy
- Nút chính **+ Đặt bàn** (đỏ cam, bên phải)

### 4.2 Kiểu xem Danh sách
Bảng các lượt đặt của ngày đang chọn, sắp theo giờ đến tăng dần.

| Cột | Ví dụ |
|---|---|
| Giờ đến | 18:30 |
| Tên khách | Nguyễn Thị Lan |
| SĐT | 0905 123 456 |
| Số người | 6 |
| Bàn | B08 (hoặc "Chưa xếp bàn") |
| Ghi chú | Cần ghế trẻ em |
| Trạng thái | Chờ / Đã đến / Hủy |
| Thao tác | Sửa, Khách đến, Hủy |

Màu badge trạng thái đặt bàn:

| Trạng thái | Màu |
|---|---|
| Chờ | vàng |
| Đã đến | xanh lá |
| Hủy | xám |

Quy tắc hiển thị:
- Dòng lượt đặt **trễ giờ** (quá giờ đến 15 phút mà vẫn Chờ) chữ giờ đổi đỏ.
- Dòng **Hủy** mờ đi và để cuối bảng.
- SĐT căn trái; số người căn giữa.

### 4.3 Kiểu xem Lịch ngày
- Lưới thời gian dọc trong ngày (ví dụ 10:00 → 22:00, mỗi vạch 30 phút), cột là các bàn hoặc nhóm theo khu vực.
- Mỗi lượt đặt là một **khối màu** nằm đúng giờ đến, độ dài mặc định 90 phút, ghi tên khách và số người.
- Màu khối theo trạng thái đặt bàn.
- Bấm khối để xem/sửa; bấm ô trống để tạo lượt đặt mới với bàn và giờ đã điền sẵn.
- Lượt đặt **chưa xếp bàn** hiện ở hàng riêng phía trên lịch.
- Dòng nhỏ phía trên: tổng số lượt đặt và tổng số khách trong ngày.
- Nếu 2 lượt đặt cùng bàn bị chồng giờ, viền khối chuyển vàng và có cảnh báo.

### 4.4 Form Đặt bàn / Sửa đặt bàn
Mở khi bấm **+ Đặt bàn** hoặc **Sửa**. Tiêu đề: "Đặt bàn mới" / "Sửa đặt bàn". Có nút **Đóng** ở góc trên.

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| Tên khách | Ô nhập | Có | |
| Số điện thoại | Ô nhập | Có | 10 chữ số, bắt đầu bằng 0 |
| Số người | Ô nhập số (có nút − +) | Có | Tối thiểu 1 |
| Ngày đến | Ô chọn ngày | Có | Mặc định ngày đang xem; không cho chọn ngày đã qua |
| Giờ đến | Ô chọn giờ | Có | Bước 15 phút, trong giờ mở cửa |
| Bàn | Ô chọn | Không | Chỉ liệt kê bàn còn trống đúng khung giờ và đủ chỗ; để trống thì ghi "Chưa xếp bàn" |
| Ghi chú | Ô nhập nhiều dòng | Không | Ví dụ: sinh nhật, cần ghế trẻ em |
| Trạng thái | 3 nút chọn | Có | Chờ (mặc định) / Đã đến / Hủy |

- Khi chọn bàn mà số chỗ nhỏ hơn số người: hiện dòng cảnh báo vàng "Bàn này chỉ có 4 chỗ", vẫn cho lưu.
- Cuối form: nút **Hủy** (viền xám) và **Lưu đặt bàn** (đỏ cam).
- Đóng form khi đã nhập dở thì hỏi xác nhận trước khi bỏ.

### 4.5 Quy tắc trạng thái đặt bàn
- **Chờ → Đã đến:** bấm "Khách đến", bàn được mở (chuyển Có khách).
- **Chờ → Hủy:** hỏi xác nhận, có thể nhập lý do (không bắt buộc); bàn giữ chỗ được nhả về Trống.
- **Đã đến** và **Hủy** là trạng thái cuối, không đổi ngược lại (muốn đặt lại thì tạo lượt đặt mới).
- Bàn chuyển sang **Đã đặt** trên sơ đồ khi còn **60 phút** nữa tới giờ đến (có thể đổi thành cấu hình sau); ngoài thời gian đó bàn vẫn hiện Trống để tiếp tục phục vụ khách vãng lai.

### 4.6 Trạng thái đặc biệt
- **Ngày chưa có lượt đặt:** hình minh họa + dòng "Chưa có lượt đặt bàn nào" + nút "Đặt bàn đầu tiên".
- **Tìm/lọc không có kết quả:** dòng "Không tìm thấy lượt đặt phù hợp".