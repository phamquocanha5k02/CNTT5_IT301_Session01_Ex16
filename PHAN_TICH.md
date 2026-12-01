# Phân tích và thiết kế: đối soát đơn hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `same_orders_v1(ours, carrier)` | `ours`: `list[str]` (danh sách mã đơn phía Shopee)<br>`carrier`: `list[str]` (danh sách mã đơn phía đơn vị vận chuyển) | `bool`: `True` nếu hai danh sách có cùng các mã đơn sau khi chuẩn hóa, mỗi mã xuất hiện cùng số lần (không kể thứ tự); `False` nếu lệch. Không làm thay đổi hai list đầu vào. | - **Bẫy 1** (khác thứ tự, khác hoa/thường, thừa khoảng trắng): trả về `True` nếu cùng mã và cùng số lần.<br>- **Bẫy 2** (cùng tập mã nhưng khác số lần xuất hiện): trả về `False`.<br>- **Bẫy 3** (khác độ dài): trả về `False` ngay sau khi so sánh `len`.<br>- **Bẫy 4** (cả hai rỗng `[]`, `[]`): trả về `True`.<br>- **Bẫy 5** (50.000 đơn mỗi bên, không sửa dữ liệu): trả về đúng kết quả và giữ nguyên hai list gốc, nhưng chạy rất chậm (vượt 3 giây do $O(n^2)$). |
| `same_orders_v2(ours, carrier)` | `ours`: `list[str]`<br>`carrier`: `list[str]` | `bool`: giống hệt `same_orders_v1` — `True` nếu khớp hoàn toàn sau chuẩn hóa (kể cả số lần lặp), `False` nếu lệch. Không làm thay đổi hai list đầu vào. | - **Bẫy 1**: trả về `True`.<br>- **Bẫy 2**: trả về `False`.<br>- **Bẫy 3**: trả về `False` ngay sau khi kiểm tra `len`.<br>- **Bẫy 4**: trả về `True`.<br>- **Bẫy 5**: trả về đúng kết quả trong thời gian rất ngắn (~0,05 giây với 50.000 đơn mỗi bên) và giữ nguyên hai list gốc. |
| `reconcile_message(ours, carrier)` | `ours`: `list[str]`<br>`carrier`: `list[str]` | `str`:<br>- `"Khớp <n> đơn."` nếu hai danh sách khác rỗng và khớp nhau.<br>- `"Lệch: có mã đơn không khớp."` nếu cùng số đơn nhưng có mã lệch hoặc khác số lần xuất hiện. | - **Bẫy 1**: `"Khớp <n> đơn."` (nếu khớp sau chuẩn hóa).<br>- **Bẫy 2**: `"Lệch: có mã đơn không khớp."`<br>- **Bẫy 3**: `"Lệch: số đơn khác nhau (<len(ours)> và <len(carrier)>)."` (kiểm tra trước, không so từng mã).<br>- **Bẫy 4**: `"Chưa có đơn để đối soát."`<br>- **Bẫy 5**: trả về `"Khớp 50000 đơn."` (hoặc thông báo lệch tương ứng) trong dưới 3 giây và giữ nguyên hai list gốc. |

## 2. Giải pháp 1

**Ý tưởng:**
Kiểm tra độ dài hai danh sách trước; nếu khác nhau thì kết luận lệch ngay (`False`). Tạo một danh sách bản sao `remaining` chứa toàn bộ mã đơn đã chuẩn hóa của `carrier` để không sửa dữ liệu gốc. Duyệt từng mã trong `ours`, chuẩn hóa rồi tìm tuyến tính trong `remaining`: nếu tìm thấy thì xóa phần tử đó khỏi `remaining` (gạch bỏ từng lần xuất hiện), nếu không tìm thấy thì trả về `False`; duyệt hết mà không lỗi thì trả về `True`.

**Minh họa trên ví dụ ở mục 1:**
Cho `ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]` và `carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]`.
1. Độ dài bằng nhau (`5 == 5`). Tạo bản sao đã chuẩn hóa: `remaining = ["DH9003", "DH9001", "DH9005", "DH9002", "DH9004"]`.
2. Xét `"DH9001"` $\rightarrow$ tìm thấy ở vị trí `1`, xóa đi $\rightarrow$ `remaining = ["DH9003", "DH9005", "DH9002", "DH9004"]`.
3. Xét `"DH9002"` $\rightarrow$ tìm thấy ở vị trí `2`, xóa đi $\rightarrow$ `remaining = ["DH9003", "DH9005", "DH9004"]`.
4. Xét `"DH9003"` $\rightarrow$ tìm thấy ở vị trí `0`, xóa đi $\rightarrow$ `remaining = ["DH9005", "DH9004"]`.
5. Xét `"DH9004"` $\rightarrow$ tìm thấy ở vị trí `1`, xóa đi $\rightarrow$ `remaining = ["DH9005"]`.
6. Xét `"DH9005"` $\rightarrow$ tìm thấy ở vị trí `0`, xóa đi $\rightarrow$ `remaining = []`.
7. Duyệt hết `ours` $\rightarrow$ trả về `True`.

**Mã giả:**
```text
HÀM same_orders_v1(ours, carrier):
    NẾU độ_dài(ours) != độ_dài(carrier):
        TRẢ VỀ False

    remaining = danh sách mới gồm normalize_code(code) với mỗi code trong carrier

    VỚI MỖI code TRONG ours:
        target = normalize_code(code)
        found_index = -1
        VỚI i TỪ 0 ĐẾN độ_dài(remaining) - 1:
            NẾU remaining[i] == target:
                found_index = i
                THOÁT vòng lặp trong
        NẾU found_index == -1:
            TRẢ VỀ False
        XÓA phần tử tại vị trí found_index khỏi remaining

    TRẢ VỀ True
```

## 3. Giải pháp 2

**Ý tưởng:**
Kiểm tra độ dài hai danh sách trước; nếu khác nhau thì trả về `False` ngay. Tạo hai danh sách mới bằng cách chuẩn hóa từng mã của `ours` và `carrier` rồi sắp xếp tăng dần bằng `sorted()` (tạo bản sao, không sửa hai danh sách gốc). Sau khi sắp xếp, hai danh sách khớp nhau khi và chỉ khi mọi cặp phần tử ở cùng chỉ số `i` đều bằng nhau.

**Minh họa trên ví dụ ở mục 1:**
Cho `ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]` và `carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]`.
1. Độ dài bằng nhau (`5 == 5`).
2. Chuẩn hóa và sắp xếp hai bản sao:
   - `sorted_ours    = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]`
   - `sorted_carrier = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]`
3. So sánh từng cặp chỉ số `i = 0, 1, 2, 3, 4`: tất cả đều bằng nhau (`"DH9001" == "DH9001"`, ..., `"DH9005" == "DH9005"`).
4. Không có vị trí nào lệch $\rightarrow$ trả về `True`.

**Mã giả:**
```text
HÀM same_orders_v2(ours, carrier):
    NẾU độ_dài(ours) != độ_dài(carrier):
        TRẢ VỀ False

    sorted_ours = sắp_xếp_tăng_dần([normalize_code(code) với mỗi code trong ours])
    sorted_carrier = sắp_xếp_tăng_dần([normalize_code(code) với mỗi code trong carrier])

    VỚI i TỪ 0 ĐẾN độ_dài(sorted_ours) - 1:
        NẾU sorted_ours[i] != sorted_carrier[i]:
            TRẢ VỀ False

    TRẢ VỀ True
```

## 4. Đo thời gian bằng timeit

Kịch bản đo: hai danh sách có `n` mã đơn khớp nhau (`"DH000000"` đến `"DH..."`), danh sách `carrier` viết thường, có khoảng trắng ở hai đầu và được xáo trộn thứ tự cố định bằng `random.Random(42)` (trường hợp hai bên khớp hoàn toàn nên phải duyệt đến phần tử cuối cùng). Thời gian mỗi ô là trung bình 1 lần chạy (đo bằng `timeit.timeit` với `number=3` cho Giải pháp 1 và `number=50` cho Giải pháp 2).

| n | Giải pháp 1 (giây) | Giải pháp 2 (giây) |
|---|---|---|
| 1.000 | 0.009664 | 0.000526 |
| 2.000 | 0.035182 | 0.001180 |
| 4.000 | 0.157807 | 0.003077 |

*Đo thêm ở quy mô bài toán (`n = 50.000`, `number=10`): Giải pháp 2 chỉ mất **0.050144 giây**, trong khi Giải pháp 1 tăng theo bậc hai (khi `n` tăng gấp đôi, thời gian tăng ~4 lần; ngoại suy lên `n = 50.000` ước tính khoảng ~24–25 giây).*

Phiên bản Python và máy đo:
- **Python:** `3.15.2` (64-bit, `MSC v.1951 AMD64`)
- **Máy đo:** Windows 11 (`10.0.26200-SP0`), CPU `Intel64 Family 6 Model 186 Stepping 2, GenuineIntel`

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | $O(n^2)$ | $O(n \log n)$ |
| Bộ nhớ phụ (Big-O) | $O(n)$ (1 danh sách bản sao `remaining`) | $O(n)$ (2 danh sách bản sao `sorted_ours`, `sorted_carrier`) |
| Kết quả đo | Chậm và tăng rất nhanh theo bậc hai: 0,0097 s ($n=1.000$) $\rightarrow$ 0,0352 s ($n=2.000$) $\rightarrow$ 0,1578 s ($n=4.000$). | Nhanh hơn hàng chục lần và tăng gần tuyến tính: 0,0005 s ($n=1.000$) $\rightarrow$ 0,0012 s ($n=2.000$) $\rightarrow$ 0,0031 s ($n=4.000$); ở $n=50.000$ chỉ mất 0,0501 s. |
| Dễ đọc, dễ bảo trì | Dễ hiểu về mặt trực giác (giống cách dò tay gạch bỏ), nhưng có vòng lặp lồng nhau và thao tác `pop` làm biến đổi danh sách phụ. | Rất ngắn gọn, rõ ràng, khai báo ý định trực tiếp (chuẩn hóa $\rightarrow$ sắp xếp $\rightarrow$ so từng cặp), ít nguy cơ sai sót chỉ số. |
| Phù hợp với bối cảnh | Không phù hợp: với 50.000 đơn ngày sale sẽ mất ~24–25 giây, vi phạm giới hạn 3 giây. | Rất phù hợp: không cần `set`/`dict`, giữ nguyên dữ liệu gốc và xử lý 50.000 đơn chỉ trong ~0,05 giây (nhanh gấp ~60 lần so với giới hạn 3 giây). |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (`same_orders_v2`)** cho `reconcile_message`. Dựa trên bảng so sánh:
1. **Đáp ứng yêu cầu hiệu năng:** Với độ phức tạp thời gian $O(n \log n)$, Giải pháp 2 chạy 50.000 đơn mỗi bên chỉ mất ~0,05 giây — thấp hơn rất nhiều so với ngưỡng 3 giây, trong khi Giải pháp 1 ($O(n^2)$) chậm hơn ~51 lần ngay ở $n = 4.000$ và không thể đáp ứng ở $n = 50.000$.
2. **Đánh đổi bộ nhớ hợp lý:** Cả hai giải pháp đều dùng bộ nhớ phụ $O(n)$ (Giải pháp 2 tạo 2 bản sao thay vì 1, hoàn toàn không đáng kể với 50.000 chuỗi ngắn) và đều bảo toàn nguyên vẹn hai danh sách gốc.
3. **Dễ đọc, dễ bảo trì:** Mã nguồn ngắn gọn, không lồng vòng lặp, xử lý chính xác tự nhiên cả trường hợp mã lặp nhiều lần (Bẫy 2) lẫn khác thứ tự/định dạng (Bẫy 1).

## 6. Chạy tay

Đầu vào (Bẫy 2):
- `ours    = ["DH9001", "DH9001", "DH9002"]`
- `carrier = ["DH9001", "DH9002", "DH9002"]`

| Bước | Giải pháp 1 (`same_orders_v1`) | Giải pháp 2 (`same_orders_v2`) |
|---|---|---|
| 1 | Kiểm tra độ dài: `len(ours) == 3`, `len(carrier) == 3` (bằng nhau, tiếp tục). | Kiểm tra độ dài: `len(ours) == 3`, `len(carrier) == 3` (bằng nhau, tiếp tục). |
| 2 | Tạo bản sao đã chuẩn hóa: `remaining = ["DH9001", "DH9002", "DH9002"]`. | Chuẩn hóa và sắp xếp hai bản sao:<br>`sorted_ours = ["DH9001", "DH9001", "DH9002"]`<br>`sorted_carrier = ["DH9001", "DH9002", "DH9002"]` |
| 3 | Xét `ours[0] = "DH9001"` $\rightarrow$ `target = "DH9001"`. Duyệt `remaining`: tại `i = 0`, `remaining[0] == "DH9001"` $\rightarrow$ `found_index = 0`, thoát vòng trong và xóa `remaining[0]`. Còn `remaining = ["DH9002", "DH9002"]`. | So sánh `i = 0`: `sorted_ours[0]` (`"DH9001"`) `==` `sorted_carrier[0]` (`"DH9001"`) $\rightarrow$ khớp, tiếp tục. |
| 4 | Xét `ours[1] = "DH9001"` $\rightarrow$ `target = "DH9001"`. Duyệt `remaining`: `i = 0` (`"DH9002"` $\neq$ `"DH9001"`), `i = 1` (`"DH9002"` $\neq$ `"DH9001"`). Hết vòng trong, `found_index == -1` $\rightarrow$ **trả về `False`**. | So sánh `i = 1`: `sorted_ours[1]` (`"DH9001"`) `!=` `sorted_carrier[1]` (`"DH9002"`) $\rightarrow$ lệch, **trả về `False`**. |
