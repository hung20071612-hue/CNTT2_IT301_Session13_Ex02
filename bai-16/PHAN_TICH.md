# Phân tích và thiết kế: điểm đánh giá tài xế

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `averages_v1` | `ratings` (`list[tuple[str, object]]`), `drivers` (`list[str]`) | `dict[str, tuple[float \| None, int]]`: mã tài xế đã chuẩn hóa ánh xạ sang `(trung bình làm tròn 2 chữ số, số đánh giá hợp lệ)`, giữ thứ tự của `drivers` | Bẫy 1 (sao 0, 6, 4.5, `"5"`): bỏ qua, không cộng tổng/đếm. Bẫy 2 (chưa có đánh giá hợp lệ): `(None, 0)`. Bẫy 4 (chữ thường, khoảng trắng, tài xế ngoài `drivers`): chuẩn hóa bằng `normalize`; tài xế ngoài `drivers` không xuất hiện. `drivers` rỗng trả `{}`; `ratings` rỗng trả `(None, 0)` cho từng tài xế. Bẫy 5: đúng nhưng chạy chậm với dữ liệu lớn |
| `averages_v2` | `ratings` (`list[tuple[str, object]]`), `drivers` (`list[str]`) | Giống hệt `averages_v1` | Giống hệt `averages_v1`; riêng Bẫy 5 (200.000 đánh giá, 20.000 tài xế) chạy xong rất nhanh (< 2 giây) |
| `warning_lines` | `ratings` (`list[tuple[str, object]]`), `drivers` (`list[str]`), `threshold` (`float \| int`) | `list[str]`, mỗi tài xế có từ 3 đánh giá hợp lệ và trung bình `< threshold` là 1 dòng `"<mã>: <tb> sao (<số> đánh giá) - cần nhắc nhở"`, theo thứ tự `drivers` | Bẫy 1: không tính sao sai. Bẫy 2: `(None, 0)` không lỗi chia cho 0, không cảnh báo. Bẫy 3 (1–2 đánh giá thấp): không cảnh báo. Bẫy 4: chuẩn hóa mã, bỏ qua tài xế ngoài `drivers`. Không có ai bị nhắc trả `["Không có tài xế cần nhắc nhở"]`. Bẫy 5: dùng `averages_v2`, hoàn tất < 2 giây |

## 2. Giải pháp 1

Ý tưởng: Duyệt từng tài xế trong `drivers` (sau khi chuẩn hóa và bỏ trùng); với mỗi tài xế, quét lại toàn bộ `ratings` từ đầu đến cuối để cộng dồn tổng sao và đếm số lượt đánh giá hợp lệ khớp mã tài xế. Nếu có ít nhất 1 lượt hợp lệ thì gán `(round(tổng / đếm, 2), đếm)`, ngược lại gán `(None, 0)`. Cách làm đơn giản, không cần cấu trúc trung gian nhưng phải lặp lại danh sách đánh giá $k$ lần.

Minh họa trên ví dụ ở mục 1: Với `drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]`, thuật toán duyệt qua 12 đánh giá 4 lần: lần 1 gom `TX1001` (`5 + 4 + 5 = 14`, 3 lượt → `(4.67, 3)`), lần 2 gom `TX1002` (`3 + 4 + 3 = 10`, 3 lượt, bỏ `0` → `(3.33, 3)`), lần 3 gom `TX1003` (`4 + 3 + 4 = 11`, 3 lượt, bỏ `6` → `(3.67, 3)`), lần 4 tìm `TX1004` không có lượt nào → `(None, 0)`.

Mã giả:

    hàm averages_v1(ratings, drivers):
        ket_qua = {}
        với mỗi tai_xe_goc trong drivers:
            ma = normalize(tai_xe_goc)
            nếu ma đã có trong ket_qua: tiếp tục
            tong = 0; dem = 0
            với mỗi (ma_goc, sao) trong ratings:
                nếu normalize(ma_goc) == ma và is_valid_stars(sao):
                    tong += sao
                    dem += 1
            ket_qua[ma] = (round(tong / dem, 2), dem) nếu dem > 0 ngược lại (None, 0)
        trả về ket_qua

## 3. Giải pháp 2

Ý tưởng: Dùng bảng băm `dict` (`thong_ke`) khởi tạo trước khóa là từng mã tài xế đã chuẩn hóa trong `drivers` với giá trị `[0, 0]` (`[tổng sao, số đánh giá hợp lệ]`) để vừa giữ đúng thứ tự `drivers`, vừa lọc nhanh tài xế hợp lệ trong $O(1)$ trung bình. Sau đó chỉ duyệt `ratings` đúng một lượt: chuẩn hóa mã, nếu mã có trong `thong_ke` và số sao hợp lệ thì cộng dồn tại chỗ. Cuối cùng duyệt `thong_ke` để tính điểm trung bình và tạo `dict` kết quả.

Minh họa trên ví dụ ở mục 1: Khởi tạo `{'TX1001': [0, 0], 'TX1002': [0, 0], 'TX1003': [0, 0], 'TX1004': [0, 0]}`. Quét 1 lượt qua 12 đánh giá: bỏ `('TX1003', 6)` và `('TX1002', 0)` vì sai số sao, bỏ `('TX1009', 5)` vì ngoài `drivers`; các lượt còn lại cộng thẳng vào mục tương ứng. Kết quả thu được `{'TX1001': (4.67, 3), 'TX1002': (3.33, 3), 'TX1003': (3.67, 3), 'TX1004': (None, 0)}`.

Mã giả:

    hàm averages_v2(ratings, drivers):
        thong_ke = {}
        với mỗi tai_xe_goc trong drivers:
            ma = normalize(tai_xe_goc)
            nếu ma chưa có trong thong_ke:
                thong_ke[ma] = [0, 0]
        với mỗi (ma_goc, sao) trong ratings:
            ma = normalize(ma_goc)
            nếu ma có trong thong_ke và is_valid_stars(sao):
                thong_ke[ma][0] += sao
                thong_ke[ma][1] += 1
        ket_qua = {}
        với mỗi ma, (tong, dem) trong thong_ke:
            ket_qua[ma] = (round(tong / dem, 2), dem) nếu dem > 0 ngược lại (None, 0)
        trả về ket_qua

## 4. Đo thời gian và số thao tác

Đo bằng `timeit` (`number=1`), dữ liệu `ratings = [("TX%05d" % (i % k), 1 + i % 5) for i in range(n)]`, `drivers = ["TX%05d" % i for i in range(k)]` với $k = n / 10$. Số thao tác đếm bằng biến đếm: GP1 đếm số lần so sánh mã `normalize(ma_goc) == ma_tai_xe`; GP2 đếm số lần tra cứu khóa `ma_tai_xe in thong_ke`.

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| n = 10.000, k = 1.000 | 2,8121 | 0,0119 | 10.000.000 | 10.000 |
| n = 20.000, k = 2.000 | 11,4224 | 0,0248 | 40.000.000 | 20.000 |
| n = 40.000, k = 4.000 | 47,6555 | 0,0450 | 160.000.000 | 40.000 |

Phiên bản Python và máy đo: Python 3.10.16, Linux-4.19.0-gvisor-x86_64-with-glibc2.36 (CPU x86_64).

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | $O(k \cdot n)$ (bậc hai khi $k \propto n$) | $O(k + n)$ trung bình (tuyến tính) |
| Bộ nhớ phụ (Big-O) | $O(k)$ (chỉ lưu `dict` kết quả) | $O(k)$ (lưu `dict` `thong_ke` và `dict` kết quả) |
| Kết quả đo | Tăng ~4 lần mỗi khi tăng gấp đôi $n, k$ (2,81 s → 11,42 s → 47,66 s) | Tăng ~2 lần mỗi khi tăng gấp đôi $n, k$ (0,012 s → 0,025 s → 0,045 s); ở n = 40.000 nhanh hơn ~1.059 lần |
| Dễ đọc, dễ bảo trì | Ngắn gọn, dễ hiểu nhưng lồng hai vòng lặp | Rõ ràng, tách 3 bước riêng (khởi tạo, gom nhóm, tính trung bình), dễ bổ sung chỉ số khác |
| Phù hợp với bối cảnh | Không phù hợp: với 200.000 đánh giá và 20.000 tài xế sẽ cần $4 \times 10^9$ lần quét, vượt xa giới hạn 2 giây | Rất phù hợp: `warning_lines` chạy trên 200.000 đánh giá và 20.000 tài xế chỉ mất **0,4952 giây** (< 2 giây) |

Giải pháp được chọn và lý do: Chọn **Giải pháp 2 (`averages_v2`)** cho `warning_lines` vì đạt độ phức tạp thời gian tuyến tính $O(k + n)$ trung bình, giữ nguyên bộ nhớ phụ $O(k)$, dễ bảo trì và hoàn thành bài toán thực tế (200.000 đánh giá, 20.000 tài xế) trong 0,4952 giây (< 2 giây), trong khi Giải pháp 1 bùng nổ bậc hai $O(k \cdot n)$ (ở n = 40.000 đã mất 47,66 giây).

## 6. Chạy tay

| Bước | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| 1 | Xét `TX1001`: tổng = 14, đếm = 3 → `(4.67, 3)` | `('TX1001', 5)` [cộng] → `TX1001:(5,1), TX1002:(0,0), TX1003:(0,0), TX1004:(0,0)` |
| 2 | Xét `TX1002`: tổng = 10, đếm = 3 → `(3.33, 3)` | `('TX1002', 3)` [cộng] → `TX1001:(5,1), TX1002:(3,1), TX1003:(0,0), TX1004:(0,0)` |
| 3 | Xét `TX1003`: tổng = 11, đếm = 3 → `(3.67, 3)` | `('tx1001 ', 4)` [cộng] → `TX1001:(9,2), TX1002:(3,1), TX1003:(0,0), TX1004:(0,0)` |
| 4 | Xét `TX1004`: tổng = 0, đếm = 0 → `(None, 0)` | `('TX1003', 4)` [cộng] → `TX1001:(9,2), TX1002:(3,1), TX1003:(4,1), TX1004:(0,0)` |
| 5 | *(đã hoàn tất)* | `('TX1002', 4)` [cộng] → `TX1001:(9,2), TX1002:(7,2), TX1003:(4,1), TX1004:(0,0)` |
| 6 | *(đã hoàn tất)* | `('TX1002', 3)` [cộng] → `TX1001:(9,2), TX1002:(10,3), TX1003:(4,1), TX1004:(0,0)` |
| 7 | *(đã hoàn tất)* | `('TX1003', 6)` [sao sai] → `TX1001:(9,2), TX1002:(10,3), TX1003:(4,1), TX1004:(0,0)` |
| 8 | *(đã hoàn tất)* | `('TX1003', 3)` [cộng] → `TX1001:(9,2), TX1002:(10,3), TX1003:(7,2), TX1004:(0,0)` |
| 9 | *(đã hoàn tất)* | `('TX1002', 0)` [sao sai] → `TX1001:(9,2), TX1002:(10,3), TX1003:(7,2), TX1004:(0,0)` |
| 10 | *(đã hoàn tất)* | `('TX1009', 5)` [ngoài drivers] → `TX1001:(9,2), TX1002:(10,3), TX1003:(7,2), TX1004:(0,0)` |
| 11 | *(đã hoàn tất)* | `('TX1003', 4)` [cộng] → `TX1001:(9,2), TX1002:(10,3), TX1003:(11,3), TX1004:(0,0)` |
| 12 | *(đã hoàn tất)* | `('TX1001', 5)` [cộng] → `TX1001:(14,3), TX1002:(10,3), TX1003:(11,3), TX1004:(0,0)` |

Số lần duyệt qua danh sách đánh giá: giải pháp 1 là **4 lần**, giải pháp 2 là **1 lần**.

Số phép so sánh: giải pháp 1 **48** phép so sánh mã (`4 × 12`), giải pháp 2 **12** phép tra cứu khóa bảng băm (`1 × 12`).
