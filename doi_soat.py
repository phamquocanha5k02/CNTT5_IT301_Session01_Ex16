"""Đối soát danh sách đơn giữa hệ thống Shopee và đơn vị vận chuyển."""


def normalize_code(code):
    """Có sẵn: chuẩn hóa mã đơn (bỏ khoảng trắng hai đầu, chữ hoa)."""
    return code.strip().upper()


def same_orders_v1(ours, carrier):
    """Giải pháp 1: Chuẩn hóa bản sao của carrier rồi duyệt từng mã trong ours để tìm và gạch bỏ.

    Ý tưởng:
        - Kiểm tra độ dài hai danh sách trước; nếu khác nhau thì trả về False ngay.
        - Tạo danh sách bản sao `remaining` chứa các mã đã chuẩn hóa của `carrier` (không sửa dữ liệu gốc).
        - Với mỗi mã trong `ours`, chuẩn hóa rồi duyệt tìm trong `remaining`; nếu thấy thì xóa phần tử đó đi
          (đảm bảo đúng số lần xuất hiện), nếu không thấy thì trả về False.
    Độ phức tạp:
        - Thời gian: O(n^2) trong trường hợp xấu nhất (hai danh sách khớp nhưng ngược thứ tự).
        - Bộ nhớ phụ: O(n) để lưu danh sách bản sao `remaining`.
    """
    if len(ours) != len(carrier):
        return False

    remaining = [normalize_code(code) for code in carrier]
    for code in ours:
        target = normalize_code(code)
        found_index = -1
        for i in range(len(remaining)):
            if remaining[i] == target:
                found_index = i
                break
        if found_index == -1:
            return False
        remaining.pop(found_index)

    return True


def same_orders_v2(ours, carrier):
    """Giải pháp 2: Chuẩn hóa, sắp xếp bản sao hai danh sách rồi so sánh từng cặp phần tử.

    Ý tưởng:
        - Kiểm tra độ dài hai danh sách trước; nếu khác nhau thì trả về False ngay.
        - Tạo hai danh sách mới đã chuẩn hóa và sắp xếp tăng dần bằng `sorted()` (không sửa dữ liệu gốc).
        - Duyệt song song và so sánh từng cặp phần tử ở cùng vị trí; chỉ cần một vị trí khác nhau là trả về False.
    Độ phức tạp:
        - Thời gian: O(n log n) do bước sắp xếp Timsort chi phối.
        - Bộ nhớ phụ: O(n) để lưu hai danh sách đã chuẩn hóa và sắp xếp.
    """
    if len(ours) != len(carrier):
        return False

    sorted_ours = sorted(normalize_code(code) for code in ours)
    sorted_carrier = sorted(normalize_code(code) for code in carrier)

    for i in range(len(sorted_ours)):
        if sorted_ours[i] != sorted_carrier[i]:
            return False

    return True


def reconcile_message(ours, carrier):
    """Trả về thông báo đối soát, sử dụng giải pháp 2 (`same_orders_v2`).

    Ý tưởng:
        - Xử lý trường hợp cả hai danh sách đều rỗng.
        - Kiểm tra lệch số lượng đơn trước để trả lời ngay mà không cần so sánh từng mã.
        - Gọi `same_orders_v2` (O(n log n)) để đáp ứng yêu cầu 50.000 đơn trong dưới 3 giây.
    Độ phức tạp:
        - Thời gian: O(n log n) khi hai danh sách cùng độ dài khác 0; O(1) khi rỗng hoặc lệch số đơn.
        - Bộ nhớ phụ: O(n) khi cần đối soát chi tiết; O(1) khi kết luận sớm.
    """
    if len(ours) == 0 and len(carrier) == 0:
        return "Chưa có đơn để đối soát."

    if len(ours) != len(carrier):
        return f"Lệch: số đơn khác nhau ({len(ours)} và {len(carrier)})."

    if same_orders_v2(ours, carrier):
        return f"Khớp {len(ours)} đơn."

    return "Lệch: có mã đơn không khớp."


if __name__ == "__main__":
    ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
    carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]
    print("Ngày 11/11:", same_orders_v1(ours, carrier), same_orders_v2(ours, carrier), "|", reconcile_message(ours, carrier))
    print("Thiếu một đơn:", reconcile_message(ours, carrier[:4]))
    twice = ["DH9001", "DH9001", "DH9002"]
    print("Trùng số lần khác nhau:", same_orders_v1(twice, ["DH9001", "DH9002", "DH9002"]), same_orders_v2(twice, ["DH9001", "DH9002", "DH9002"]))
    print("Sai một mã:", reconcile_message(ours, ["DH9003", "DH9001", "DH9005", "DH9002", "DH9006"]))
    print("Hai bên chưa có đơn:", reconcile_message([], []))
    print("List của đơn vị vận chuyển giữ nguyên:", carrier)
