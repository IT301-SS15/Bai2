VALID_STATUSES = ("Sẵn sàng", "Đang chở khách", "Nghỉ")


def normalize(code):
    """Có sẵn. Chuẩn hóa mã tài xế: bỏ khoảng trắng thừa và viết hoa."""
    return str(code).strip().upper()


class HashTable:
    """Có sẵn. Bảng băm tự mở rộng (separate chaining), không dùng dict của Python."""

    def __init__(self, capacity=8):
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0

    def _hash(self, key):
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % len(self._buckets)
        return h

    def _resize(self):
        old_buckets = self._buckets
        self._buckets = [[] for _ in range(len(old_buckets) * 2)]
        self._size = 0
        for bucket in old_buckets:
            for k, v in bucket:
                self.put(k, v)

    def put(self, key, value):
        if self._size >= len(self._buckets) * 0.7:
            self._resize()
        idx = self._hash(key)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1

    def get(self, key):
        idx = self._hash(key)
        for k, v in self._buckets[idx]:
            if k == key:
                return v
        return None

    def contains(self, key):
        return self.get(key) is not None

    def size(self):
        return self._size


def is_valid_code(code):
    """Kiểm tra mã tài xế (đã chuẩn hóa) có dạng TX + 4 hoặc 5 chữ số hay không."""
    norm = normalize(code)
    if not norm.startswith("TX"):
        return False
    digits = norm[2:]
    return len(digits) in (4, 5) and digits.isdigit()


class DriverRegistry:
    """Sổ tài xế dùng HashTable tự cài để tra cứu, đổi trạng thái và đếm sẵn sàng O(1)."""

    def __init__(self):
        self._table = HashTable()
        self._available_count = 0

    def register(self, code, name):
        norm = normalize(code)
        if not is_valid_code(norm):
            return f"Mã không hợp lệ: {norm}"
        # O(1) trung bình nhờ tra cứu trực tiếp trên HashTable
        if self._table.contains(norm):
            return f"Mã đã tồn tại: {norm}"
        # Lưu list [name, status] để set_status có thể cập nhật tại chỗ (in-place)
        self._table.put(norm, [name, "Nghỉ"])
        return f"Đã đăng ký {norm}: {name}"

    def set_status(self, code, status):
        # Kiểm tra trạng thái hợp lệ trước khi tra tài xế theo đúng đặc tả
        if status not in VALID_STATUSES:
            return f"Trạng thái không hợp lệ: {status}"
        norm = normalize(code)
        record = self._table.get(norm)
        if record is None:
            return f"Không có tài xế {norm}"
        old_status = record[1]
        if old_status != status:
            record[1] = status
            # Cập nhật bộ đếm O(1) ngay khi có thay đổi trạng thái
            if old_status != "Sẵn sàng" and status == "Sẵn sàng":
                self._available_count += 1
            elif old_status == "Sẵn sàng" and status != "Sẵn sàng":
                self._available_count -= 1
        return f"{norm}: {status}"

    def lookup(self, code):
        norm = normalize(code)
        record = self._table.get(norm)
        if record is None:
            return f"Không có tài xế {norm}"
        return f"{norm} | {record[0]} | {record[1]}"

    def count_available(self):
        # Trả về trực tiếp biến đếm -> O(1)
        return self._available_count


if __name__ == "__main__":
    registry = DriverRegistry()
    print(registry.register("tx1001 ", "Nguyễn Văn An"))
    print(registry.register(" TX1002", "Trần Thị Bình"))
    print(registry.register("TX1001", "Lê Văn Giả"))
    print(registry.register("TX12a4", "Phạm Sai"))
    print(registry.set_status("TX1001", "Sẵn sàng"))
    print(registry.set_status("tx1002", "Sẵn sàng"))
    print(registry.set_status("TX1002", "Đang chở khách"))
    print(registry.set_status("TX1001", "Sẵn sàng"))
    print(registry.set_status("TX9999", "Sẵn sàng"))
    print(registry.set_status("TX1001", "Bay"))
    print(registry.lookup("TX1002"), "/", registry.lookup("TX7777"))
    print("Đang sẵn sàng:", registry.count_available())
