"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa."""
    normalized = text.strip().upper()
    digits = normalized[2:11]
    if (
        len(normalized) != 13
        or not normalized.startswith("EE")
        or not normalized.endswith("VN")
        or not (digits.isascii() and digits.isdigit())
    ):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return normalized


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.codes = sorted(codes)
        self.code_set = set(self.codes)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list."""
        pos = bisect_left(self.codes, code)
        return pos < len(self.codes) and self.codes[pos] == code

    def has_set(self, code):
        """Có số hiệu trong set không."""
        return code in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list)."""
        code = check_code(text)
        pos = bisect_left(self.codes, code)
        if pos < len(self.codes) and self.codes[pos] == code:
            raise ValueError(f"Số hiệu đã có: {code}")
        self.codes.insert(pos, code)
        self.code_set.add(code)
        return (code, pos)

    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu."""
        code = check_code(text)
        pos = bisect_left(self.codes, code)
        if pos == len(self.codes) or self.codes[pos] != code:
            raise ValueError(f"Không có số hiệu: {code}")
        self.codes.pop(pos)
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập."""
        raw_tokens = text.replace(",", " ").split()
        if not raw_tokens:
            raise ValueError("Chưa nhập số hiệu nào")

        # Kiểm tra hợp lệ toàn bộ trước khi phân loại để một số hiệu sai báo lỗi cả lượt
        valid_codes = [check_code(token) for token in raw_tokens]
        found_codes = []
        missing_codes = []
        for code in valid_codes:
            if self.has_list(code):
                found_codes.append(code)
            else:
                missing_codes.append(code)
        return (found_codes, missing_codes)


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20."""
    rng = random.Random(20)
    results = []
    for size in sizes:
        sample_codes = [f"EE{num:09d}VN" for num in rng.sample(range(10 ** 9), size)]
        tracker = Tracker(sample_codes)

        # Tạo queries số hiệu kiểm tra: nửa có trong kho, nửa ngẫu nhiên
        half = queries // 2
        query_codes = [rng.choice(tracker.codes) for _ in range(half)]
        query_codes.extend(f"EE{rng.randrange(10 ** 9):09d}VN" for _ in range(queries - half))

        list_ms = timeit.timeit(lambda: [tracker.has_list(q) for q in query_codes], number=1) * 1000
        set_ms = timeit.timeit(lambda: [tracker.has_set(q) for q in query_codes], number=1) * 1000
        list_kb = sys.getsizeof(tracker.codes) / 1024
        set_kb = sys.getsizeof(tracker.code_set) / 1024
        results.append((size, list_ms, set_ms, list_kb, set_kb))
    return results
