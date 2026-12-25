# Phân tích và thiết kế: tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | không | mỗi tàu một dòng `GMD03 \| 610 container` | không |
| 2. Thêm tàu | mã tàu (chuỗi), số container (chuỗi → int 1..5000) | `Đã thêm GMD06` (mã đổi sang chữ hoa, bỏ khoảng trắng) | `Mã tàu phải có dạng GMD và 2 chữ số`; `Mã tàu đã có: <mã>`; `Số container phải là số nguyên từ 1 đến 5000` |
| 3. Chọn giải pháp | 1 hoặc 2 (chuỗi) | `Đang dùng giải pháp <g>` | `Giải pháp phải là 1 hoặc 2` |
| 4. Tìm tốc độ nhỏ nhất | số giờ cho phép (chuỗi → int 1..10000) | số giờ từng tàu; `Tốc độ nhỏ nhất: <s> container/giờ, tổng <h>/<T> giờ`; `Giải pháp <g>: <k> lần kiểm tra` | `Số giờ phải là số nguyên từ 1 đến 10000`; `Không thể xong <n> tàu trong <T> giờ`; `Chưa có tàu nào` |
| 5. Đo | không | bảng n = 100, 200, 400 (số giờ 3n) | không |
| 6. Thoát | không | `Tạm biệt!` | chọn sai menu: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Hai hàm tìm tốc độ trả `(tốc độ, số lần gọi hours_needed)`, không sửa danh sách tàu.

## 2. Luồng chương trình

    ships = make_ships(); giải pháp = 2
    lặp:
        in menu, đọc lựa chọn
        1: in hàng chờ
        2: đọc mã, số container, add_ship, in "Đã thêm"
        3: in menu phụ, đọc 1/2, đổi giải pháp
        4: đọc số giờ, check_hours, chạy giải pháp đang dùng, in từng tàu, tổng kết, số lần kiểm tra
        5: in bảng đo
        6: tạm biệt, thoát
        khác: báo lựa chọn không hợp lệ
        gặp ValueError: in "Lỗi: <thông báo>", quay lại menu

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

Bảng `hours_needed` trên dữ liệu mẫu (340, 125, 610, 90, 455 container):

| Tốc độ s | 1 | 10 | 50 | 89 | 90 | 91 | 100 | 200 | 610 |
|---|---|---|---|---|---|---|---|---|---|
| Tổng giờ | 1620 | 163 | 35 | 21 | 20 | 19 | 19 | 11 | 5 |

Tốc độ càng lớn thì số giờ càng ít (không bao giờ tăng): mỗi tàu cần `ceil(c / s)` giờ, và `ceil(c / s)` không tăng khi `s` tăng, nên tổng cũng vậy. Do đó tập các tốc độ "kịp" là một đoạn liền `[s*, ∞)`, và cần tìm phần tử đầu tiên của đoạn đó.

Vì sao đoạn tìm là `[1, tàu lớn nhất]`: tốc độ nguyên nhỏ nhất có thể là 1. Với `s` bằng số container của tàu lớn nhất, mỗi tàu đúng 1 giờ, tổng là số tàu `n`, mà `n <= hours` (đã kiểm tra khả thi), nên `s = max` luôn kịp. Tăng thêm thì tổng giờ vẫn là `n`, không lợi gì, nên đáp án không vượt quá `max`.

**Giải pháp 1: thử lần lượt**

    s = 1
    lặp: nếu hours_needed(ships, s) <= hours thì trả s
         s = s + 1

**Giải pháp 2: tìm nhị phân trên tốc độ**

    low = 1; high = max container; best = high
    khi low <= high:
        mid = (low + high) // 2
        nếu hours_needed(ships, mid) <= hours: best = mid; high = mid - 1
        ngược lại: low = mid + 1
    trả best

Cả hai gọi `check_feasible` trước: không có tàu thì `Chưa có tàu nào`, số giờ ít hơn số tàu thì `Không thể xong <n> tàu trong <T> giờ`, nên không lặp mãi.

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

**Bất biến**: `best` luôn là một tốc độ kịp (ban đầu `high = 610` kịp vì mỗi tàu 1 giờ, tổng 5 <= 20); mọi tốc độ nhỏ hơn `low` đều không kịp; đáp án nằm trong `[low, best]`. Mỗi vòng đoạn `[low, high]` giảm khoảng một nửa nên dừng sau tối đa `floor(log2(max)) + 1` vòng. Khi `low > high` thì đáp án là `best`.

Chạy tay với 20 giờ (tính `hours_needed` từ bảng ở mục 3 hoặc trực tiếp):

| Vòng | low | high | mid | Số giờ | Kịp (<= 20)? | best sau vòng |
|---|---|---|---|---|---|---|
| 1 | 1 | 610 | 305 | 8 | có | 305 |
| 2 | 1 | 304 | 152 | 13 | có | 152 |
| 3 | 1 | 151 | 76 | 24 | không | 152 |
| 4 | 77 | 151 | 114 | 16 | có | 114 |
| 5 | 77 | 113 | 95 | 19 | có | 95 |
| 6 | 77 | 94 | 85 | 22 | không | 95 |
| 7 | 86 | 94 | 90 | 20 | có | 90 |
| 8 | 86 | 89 | 87 | 22 | không | 90 |
| 9 | 88 | 89 | 88 | 21 | không | 90 |
| 10 | 89 | 89 | 89 | 21 | không | 90 |

Sau vòng 10: `low = 90 > high = 89`, dừng. Kết quả **90 container/giờ, 10 lần kiểm tra**; 89 cho 21 giờ (không kịp) nên 90 là nhỏ nhất.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (thử lần lượt) | Giải pháp 2 (nhị phân trên đáp án) |
|---|---|---|
| Tốc độ | O(n · s*) với s* là đáp án (tối đa max): chậm | O(n · log max): rất nhanh (tối đa 13 lần kiểm tra khi max = 5000) |
| Bộ nhớ | O(1) | O(1) |
| Độ dễ đọc | Rất dễ | Dễ vừa, cần hiểu đơn điệu và bất biến |
| Dễ bảo trì | Ít lỗi, khó sai | Dễ sai cập nhật `low`, `high` (lệch một, vòng lặp vô hạn) |
| Phù hợp bối cảnh | Chỉ khi đáp án rất nhỏ hoặc ít tàu | Phù hợp hàng chờ lớn, tốc độ lên đến hàng nghìn, tính nhiều lần |

Số đo chức năng 5 (số giờ cho phép 3n):

| n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2 |
|---|---|---|---|---|
| 100 | 3.9 | 0.1 | 894 | 13 |
| 200 | 8.0 | 0.1 | 934 | 12 |
| 400 | 16.2 | 0.2 | 962 | 12 |

Số lần kiểm tra của giải pháp 1 xấp xỉ s* (hơn 900 vì số giờ cho phép là 3n nên cần tốc độ cao), còn giải pháp 2 chỉ 12 đến 13 lần. Giải pháp 1 tăng theo n (mỗi lần kiểm tra tốn O(n)), giải pháp 2 gần như phẳng.

Phiên bản Python, máy đo: Python 3.12.3, máy ảo Linux (thay bằng số đo và máy của bạn khi chạy chức năng 5).

## 6. Lựa chọn

Chọn **giải pháp 2** vì hàng chờ có thể rất dài (100.000 tàu vẫn xong trong dưới 3 giây, tối đa 13 lần kiểm tra) và đây đúng là bài toán "đáp án đơn điệu" nên tìm nhị phân rất hợp. Số lần kiểm tra chỉ phụ thuộc `log2(max)`, không phụ thuộc số tàu hay số giờ.

Giải pháp 1 hợp hơn khi dữ liệu rất nhỏ hoặc đáp án gần như chắc chắn rất nhỏ (ví dụ số giờ cho phép rất lớn nên tốc độ 1 đã kịp: 1 lần kiểm tra). Khi đó nó đơn giản, ít lỗi và nhanh ngang giải pháp 2.
