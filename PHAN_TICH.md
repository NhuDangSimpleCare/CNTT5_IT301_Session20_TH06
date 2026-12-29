# Phân tích và thiết kế: tra bưu gửi VNPost

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bưu gửi trong kho | Chọn menu `"1"` (`str`) | Danh sách số hiệu đang lưu kho theo thứ tự tăng dần: `<vị trí>. <số hiệu>` (bắt đầu từ 0) | Nếu kho trống: in `Kho hiện đang trống.` |
| 2. Nhận bưu gửi | Chọn `"2"`, nhập số hiệu (`str`, không phân biệt hoa thường, có thể có khoảng trắng thừa) | `Đã nhận <số hiệu> ở vị trí <i>` (chèn giữ thứ tự ở đầu vị trí `0`, giữa, hoặc cuối; `codes` và `code_set` luôn khớp) | Sai định dạng (`EE` + 9 chữ số + `VN`): `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Trùng số hiệu đang có: `Lỗi: Số hiệu đã có: <số hiệu>` |
| 3. Phát xong bưu gửi | Chọn `"3"`, nhập số hiệu (`str`) | `Đã phát <số hiệu>` (xóa khỏi cả `codes` và `code_set`) | Sai định dạng: `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Không có trong kho (kể cả nhỏ hơn đầu, lớn hơn cuối, hoặc kho trống): `Lỗi: Không có số hiệu: <số hiệu>` |
| 4. Kiểm tra hàng loạt | Chọn `"4"`, nhập chuỗi nhiều số hiệu cách nhau bởi khoảng trắng hoặc dấu phẩy (`str`) | `Có <k>/<n> số hiệu trong kho`; nếu có số hiệu thiếu in thêm `Không có: <các số hiệu>` (theo thứ tự nhập) | Chuỗi rỗng hoặc chỉ gồm dấu phẩy/khoảng trắng: `Lỗi: Chưa nhập số hiệu nào`. Có bất kỳ số hiệu nào sai định dạng: hủy cả lượt và in `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN` |
| 5. Đo so sánh list và set | Chọn `"5"` (`str`) | Bảng so sánh `n \| list nhị phân (ms) \| set (ms) \| list (KB) \| set (KB)` cho `n = 100000, 200000, 400000` với `20000` lần tra | Không có lỗi nhập liệu |
| 6. Thoát | Chọn `"6"` (`str`) | `Kho còn <m> bưu gửi. Tạm biệt!` và kết thúc vòng lặp | Nhập lựa chọn ngoài `1..6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và quay lại menu |

## 2. Luồng chương trình

1. Khởi tạo `tracker = Tracker(make_codes())`, tạo đồng thời `codes` (list đã xếp tăng dần) và `code_set` (set cùng phần tử).
2. Vào vòng lặp vô hạn:
   - Gọi `show_menu()` in menu 6 chức năng.
   - Đọc `choice = input("Chọn chức năng (1-6): ").strip()`.
   - Nếu `choice == "1"`: duyệt `enumerate(tracker.codes)` và in từng dòng `<i >. <code>`.
   - Nếu `choice == "2"`: đọc số hiệu, gọi `tracker.add(raw_code)` trong khối `try...except ValueError`: thành công in `Đã nhận <code> ở vị trí <pos>`; lỗi in `Lỗi: <error>`.
   - Nếu `choice == "3"`: đọc số hiệu, gọi `tracker.deliver(raw_code)` trong khối `try...except ValueError`: thành công in `Đã phát <code>`; lỗi in `Lỗi: <error>`.
   - Nếu `choice == "4"`: đọc chuỗi danh sách, gọi `tracker.batch(raw_batch)` trong khối `try...except ValueError`: thành công in số lượng có/tổng và danh sách thiếu (nếu có); lỗi in `Lỗi: <error>`.
   - Nếu `choice == "5"`: in tiêu đề bảng, gọi `benchmark()` và in từng dòng kết quả.
   - Nếu `choice == "6"`: in `Kho còn <len(tracker.codes)> bưu gửi. Tạm biệt!` rồi `break`.
   - Trường hợp khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. has_list và deliver: giải thuật, chạy tay

### Giải thuật `has_list(code)`
1. Tìm vị trí chèn trái nhất bằng tìm kiếm nhị phân: `pos = bisect_left(self.codes, code)`.
2. Kiểm tra đồng thời hai điều kiện:
   - `pos < len(self.codes)` (tránh lỗi chỉ số khi `code` lớn hơn mọi phần tử trong list hoặc list rỗng).
   - `self.codes[pos] == code` (vì `bisect_left` luôn trả về một vị trí chèn kể cả khi `code` không tồn tại).
3. Trả về `True` nếu cả hai điều kiện đúng, ngược lại `False`.

### Giải thuật `deliver(text)`
1. Chuẩn hóa và kiểm tra định dạng: `code = check_code(text)` (nếu sai định dạng sẽ ném `ValueError`).
2. Tìm vị trí bằng `pos = bisect_left(self.codes, code)`.
3. Nếu `pos == len(self.codes)` hoặc `self.codes[pos] != code`: ném `ValueError(f"Không có số hiệu: {code}")` (không thay đổi cả `codes` lẫn `code_set`).
4. Ngược lại:
   - Xóa khỏi list: `self.codes.pop(pos)`.
   - Xóa khỏi set: `self.code_set.remove(code)`.
   - Trả về `code`.

### Chạy tay trên dữ liệu mẫu
Danh sách `codes` (độ dài `8`):
`["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN", "EE100200457VN", "EE100200493VN", "EE100200520VN"]`

- **Trường hợp 1 — Số hiệu có trong kho (`"EE100200388VN"`):**
  - `has_list("EE100200388VN")`:
    - `bisect_left(codes, "EE100200388VN")` thu hẹp `[0, 8)` -> `mid = 4` (`"EE100200410VN" >= target` -> `hi = 4`) -> `mid = 2` (`"EE100200342VN" < target` -> `lo = 3`) -> `mid = 3` (`"EE100200388VN" >= target` -> `hi = 3`). Trả `pos = 3`.
    - Kiểm tra `3 < 8` (đúng) và `codes[3] == "EE100200388VN"` (đúng) -> trả `True`.
  - `deliver("EE100200388VN")`:
    - `check_code` trả `"EE100200388VN"`.
    - `pos = 3`, thỏa `pos < 8` và `codes[3] == "EE100200388VN"`.
    - `codes.pop(3)` xóa phần tử chỉ số 3 (còn 7 phần tử, vẫn xếp tăng dần); `code_set.remove("EE100200388VN")`. Trả `"EE100200388VN"`.

- **Trường hợp 2 — Số hiệu lớn hơn mọi số hiệu (`"EE100200999VN"`):**
  - `has_list("EE100200999VN")`:
    - `bisect_left(codes, "EE100200999VN")` thu hẹp `[0, 8)` -> `mid = 4` (`lo = 5`) -> `mid = 6` (`lo = 7`) -> `mid = 7` (`"EE100200520VN" < target` -> `lo = 8`). Trả `pos = 8`.
    - Kiểm tra `pos < len(codes)` là `8 < 8` (`False`), dừng ngắn mạch không truy cập `codes[8]` -> không lỗi `IndexError`, trả `False`.
  - `deliver("EE100200999VN")`:
    - `check_code` trả `"EE100200999VN"`.
    - `pos = 8 == len(codes)` -> ném `ValueError("Không có số hiệu: EE100200999VN")`; cả `codes` và `code_set` giữ nguyên.

## 4. Số đo và Big-O

Phiên bản Python, máy đo: **Python 3.14.6**, Windows 11 (AMD64), CPU 13th Gen Intel(R) Core(TM) i5-13500HX.

Kết quả chức năng 5 (20.000 lần tra mỗi kích thước `n`, hạt giống `20`):

| n | list nhị phân (ms) | set (ms) | list (KB) | set (KB) |
|---:|---:|---:|---:|---:|
| 100000 | 14.0 | 3.2 | 781 | 4096 |
| 200000 | 17.7 | 3.6 | 1563 | 8192 |
| 400000 | 17.7 | 3.0 | 3125 | 16384 |

Độ phức tạp Big-O:

| Thao tác | List xếp sẵn (tìm kiếm nhị phân) | Set (bảng băm) |
|---|---|---|
| Tra cứu (`has_list` / `has_set`) | $O(\log n)$ | $O(1)$ trung bình ($O(n)$ xấu nhất) |
| Nhận bưu gửi (`add`) | $O(n)$ (tìm vị trí $O(\log n)$, `insert` dịch phần tử $O(n)$) | $O(1)$ trung bình |
| Phát xong (`deliver`) | $O(n)$ (tìm vị trí $O(\log n)$, `pop` dịch phần tử $O(n)$) | $O(1)$ trung bình |
| Bộ nhớ cấu trúc container | Thấp (~8 byte/phần tử con trỏ) | Cao hơn ~5 lần (bảng băm luôn chừa ô trống theo lũy thừa của 2) |

Nhận xét số đo:
- Thời gian tra của `set` nhanh hơn `list` nhị phân khoảng **4–6 lần** và gần như không đổi khi `n` tăng từ 100.000 lên 400.000 ($O(1)$), còn `list` nhị phân tăng rất chậm theo $\log_2 n$.
- Bộ nhớ của `set` lớn hơn `list` khoảng **5,2 lần** (ở `n = 400.000`: 16.384 KB so với 3.125 KB).

## 5. Chọn list hay set

- **Khi nào nên chọn list xếp sẵn dù tra chậm hơn set:**
  1. Cần **in hoặc duyệt theo thứ tự** tăng dần thường xuyên (như chức năng 1 xem kho, in bảng kê theo số hiệu) mà không tốn $O(n \log n)$ để sắp xếp lại mỗi lần.
  2. Cần **truy vấn theo khoảng hoặc tìm số hiệu kế tiếp / gần nhất** (ví dụ: liệt kê các bưu gửi từ `EE100200300VN` đến `EE100200400VN`, tìm phần tử lớn hơn gần nhất bằng `bisect_left`). `set` không có thứ tự nên không làm được trực tiếp.
  3. **Giới hạn bộ nhớ RAM** chặt (thiết bị nhúng, máy quét cầm tay, hoặc lưu hàng triệu bản ghi cần tiết kiệm gấp ~5 lần bộ nhớ container).
  4. Dữ liệu **ít thay đổi** (nạp một lần rồi tra cứu nhiều) nên nhược điểm $O(n)$ khi chèn/xóa ít ảnh hưởng.

- **Đề xuất cho bưu cục VNPost:**
  - Ở bưu cục thực tế, thao tác **nhận bưu gửi** và **phát xong** diễn ra liên tục suốt ca làm việc, đồng thời nhân viên quét tra cứu hàng loạt cuối ca. Với quy mô kho lớn (hàng trăm nghìn bưu gửi), thao tác `insert`/`pop` $O(n)$ của list xếp sẵn sẽ trở thành nút thắt cổ chai khi cập nhật liên tục, trong khi **set** cho cả nhận, phát và tra cứu đều $O(1)$ trung bình và bộ nhớ ~16 MB cho 400.000 mã hoàn toàn nhỏ so với RAM máy tính hiện đại.
  - Vì vậy, **nên chọn `set`** làm cấu trúc chính cho nghiệp vụ tra cứu/nhận/phát tại bưu cục; khi nào cần in danh sách có thứ tự (chức năng 1 hoặc xuất báo cáo cuối ca) thì mới gọi `sorted(code_set)` một lần. Nếu nghiệp vụ yêu cầu vừa cập nhật nhanh $O(\log n)$ vừa luôn giữ thứ tự và tra theo khoảng, có thể nâng cấp lên cây tìm kiếm cân bằng (hoặc `SortedList` của thư viện `sortedcontainers`).
