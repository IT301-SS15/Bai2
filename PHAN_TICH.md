# Phân tích và Thiết kế giải pháp - Sổ tài xế (Xanh SM)

## 1. Phân tích Input / Output

| Hàm / Phương thức | Input (kiểu dữ liệu) | Output trường hợp thường | Output trong các bẫy |
|---|---|---|---|
| `is_valid_code(code)` | `code: str` | `True` (với `TX1001`, `tx54321`) | `False` với chuỗi rỗng, `TX`, `TX123`, `TX123456`, `TX12a4`, `AB1234` (Bẫy 3); `True` với `" tx1002 "` sau chuẩn hóa (Bẫy 1) |
| `register(code, name)` | `code: str`, `name: str` | `"Đã đăng ký TX1001: Nguyễn Văn An"` | Chuẩn hóa trước (Bẫy 1); trùng mã trả `"Mã đã tồn tại: TX1001"` (Bẫy 2); sai dạng trả `"Mã không hợp lệ: TX12A4"` (Bẫy 3) |
| `set_status(code, status)` | `code: str`, `status: str` | `"TX1001: Sẵn sàng"` | Kiểm tra trạng thái trước: `"Trạng thái không hợp lệ: Bay"`; không có mã: `"Không có tài xế TX9999"`; đổi trạng thái trùng hoặc bị từ chối không làm sai lệch bộ đếm (Bẫy 4) |
| `lookup(code)` | `code: str` | `"TX1002 \| Trần Thị Bình \| Đang chở khách"` | Không tìm thấy: `"Không có tài xế TX7777"`; nhập `" tx1002 "` hay `"Tx1002"` vẫn tìm ra `TX1002` (Bẫy 1) |
| `count_available()` | Không có | `int` (số tài xế đang `Sẵn sàng`, ví dụ `1`) | Luôn `O(1)`, không duyệt bảng, an toàn với `100.000` tài xế (Bẫy 4, Bẫy 5) |

## 2. Thiết kế giải pháp
- **Giá trị lưu trong `HashTable`:** Với mỗi khóa là mã tài xế đã chuẩn hóa (ví dụ `"TX1001"`), giá trị lưu là một `list` gồm 2 phần tử `[name, status]` (ví dụ `["Nguyễn Văn An", "Nghỉ"]`).
- **Vì sao chọn `list`?** `list` là kiểu khả biến (*mutable*). Khi `set_status` lấy ra `record = self._table.get(norm)`, nó chỉ cần cập nhật tại chỗ `record[1] = status` mà **không phải gọi `put()` lại** để băm và duyệt bucket lần thứ hai.
- **Minh họa một ô (bucket) của `HashTable` sau khi đăng ký `TX1001` và `TX1002`:**
  ```text
  _buckets[i]:
      [ ("TX1001", ["Nguyễn Văn An", "Nghỉ"]), ("TX1002", ["Trần Thị Bình", "Nghỉ"]) ]
  ```

## 3. Chạy tay 6 lệnh `set_status` của kịch bản

| Lần | Lệnh | `TX1001` | `TX1002` | `count_available` | Thông báo trả về |
|---|---|---|---|---|---|
| 1 | `set_status("TX1001", "Sẵn sàng")` | `Sẵn sàng` | `Nghỉ` | `1` | `TX1001: Sẵn sàng` |
| 2 | `set_status("tx1002", "Sẵn sàng")` | `Sẵn sàng` | `Sẵn sàng` | `2` | `TX1002: Sẵn sàng` |
| 3 | `set_status("TX1002", "Đang chở khách")` | `Sẵn sàng` | `Đang chở khách` | `1` | `TX1002: Đang chở khách` |
| 4 | `set_status("TX1001", "Sẵn sàng")` | `Sẵn sàng` | `Đang chở khách` | `1` | `TX1001: Sẵn sàng` |
| 5 | `set_status("TX9999", "Sẵn sàng")` | `Sẵn sàng` | `Đang chở khách` | `1` | `Không có tài xế TX9999` |
| 6 | `set_status("TX1001", "Bay")` | `Sẵn sàng` | `Đang chở khách` | `1` | `Trạng thái không hợp lệ: Bay` |

## 4. Vì sao `count_available()` không được duyệt cả bảng?
- Màn hình điều phối gọi `count_available()` liên tục mỗi giây (hoặc hàng trăm nghìn lần trong bài test tải). Nếu duyệt toàn bộ `n` tài xế, mỗi lần gọi tốn `O(n)`.
- **Tính toán:** Với `100.000` tài xế và `100.000` lần gọi `count_available()`, tổng số phép so sánh nếu duyệt bảng là:
  `100.000 × 100.000 = 10.000.000.000` (**10 tỷ** phép so sánh), chắc chắn vượt xa giới hạn 3 giây.
- **Giải pháp:** Duy trì biến đếm `self._available_count`, cập nhật `±1` ngay trong `set_status`. Khi đó `count_available()` chỉ cần trả về biến này với chi phí `O(1)`.

## 5. Kiểm tra mã tồn tại `O(1)` và lý do phải chuẩn hóa trước
- **Kiểm tra tồn tại:** Dùng `self._table.contains(norm)` (dựa trên hàm băm `HashTable._hash(norm)` để nhảy thẳng vào đúng bucket), nên chi phí trung bình là **`O(1)`**.
- **Vì sao phải chuẩn hóa (`normalize`) trước khi kiểm tra?** Vì `" tx1001 "`, `"Tx1001"` và `"TX1001"` có giá trị băm hoàn toàn khác nhau. Nếu không chuẩn hóa trước khi băm và kiểm tra, chúng sẽ bị xem là các tài xế khác nhau, gây lỗi đăng ký trùng hoặc không tra cứu được.

## 6. Bộ dữ liệu thử (phủ đủ 5 bẫy)

| STT | Bẫy | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Bẫy 1 (Khác kiểu) | `register(" tx1002 ", "Trần Thị Bình")`, `lookup("Tx1002")` | `"Đã đăng ký TX1002: Trần Thị Bình"`, `"TX1002 \| Trần Thị Bình \| Nghỉ"` | Khớp (PASS) |
| 2 | Bẫy 2 (Đăng ký trùng) | `register("TX1001", "An")`, `register(" tx1001 ", "Khác")` | `"Mã đã tồn tại: TX1001"`, tên cũ giữ nguyên | Khớp (PASS) |
| 3 | Bẫy 3 (Mã sai dạng) | `register("TX12a4", "Sai")`, `register("TX123", "Sai")`, `register("AB1234", "Sai")` | `"Mã không hợp lệ: TX12A4"`, `"Mã không hợp lệ: TX123"`, `"Mã không hợp lệ: AB1234"` | Khớp (PASS) |
| 4 | Bẫy 4 (Bộ đếm) | `set_status("TX1001", "Sẵn sàng")` 2 lần rồi chuyển `"Nghỉ"` | Đếm: `1` → `1` → `0` | Khớp (PASS) |
| 5 | Bẫy 4 (Lệnh từ chối) | `set_status("TX1001", "Bay")`, `set_status("TX9999", "Sẵn sàng")` | Trả lỗi, bộ đếm không đổi | Khớp (PASS) |
| 6 | Bẫy 5 (Hiệu năng) | Đăng ký `100.000` tài xế, đổi trạng thái `50.000`, gọi `count_available()` `100.000` lần | Xong `< 3 giây`, `count_available() == 50000` | Khớp (PASS) |

## 7. Độ phức tạp (Big-O)

| Hàm / Phương thức | Thời gian (trung bình) | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `normalize(code)` | `O(L)` (`L` là độ dài chuỗi mã, xem như `O(1)` vì mã chỉ 6–7 ký tự) | `O(L)` | Tạo chuỗi mới đã bỏ khoảng trắng và viết hoa |
| `is_valid_code(code)` | `O(L)` ≈ `O(1)` | `O(L)` ≈ `O(1)` | Kiểm tra tiền tố `TX` và 4–5 chữ số |
| `register(code, name)` | `O(1)` (amortized, xấu nhất `O(n)` khi `_resize()`) | `O(1)` | Kiểm tra và thêm 1 phần tử vào `HashTable` |
| `set_status(code, status)` | `O(1)` | `O(1)` | Kiểm tra `VALID_STATUSES`, tra cứu `HashTable` và sửa tại chỗ `record[1]` |
| `lookup(code)` | `O(1)` | `O(1)` | Tra cứu trực tiếp theo khóa đã băm trong `HashTable` |
| `count_available()` | `O(1)` | `O(1)` | Trả về trực tiếp biến đếm `self._available_count` |
