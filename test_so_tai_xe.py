import time
from so_tai_xe import DriverRegistry, is_valid_code


def test_is_valid_code():
    assert is_valid_code("TX1001") is True
    assert is_valid_code(" tx54321 ") is True
    assert is_valid_code("") is False
    assert is_valid_code("TX") is False
    assert is_valid_code("TX123") is False
    assert is_valid_code("TX123456") is False
    assert is_valid_code("TX12a4") is False
    assert is_valid_code("AB1234") is False


def test_register_and_normalize():
    reg = DriverRegistry()
    assert reg.register(" tx1002 ", "Trần Thị Bình") == "Đã đăng ký TX1002: Trần Thị Bình"
    assert reg.lookup("Tx1002") == "TX1002 | Trần Thị Bình | Nghỉ"
    assert reg.lookup("TX1002") == "TX1002 | Trần Thị Bình | Nghỉ"


def test_register_duplicate():
    reg = DriverRegistry()
    assert reg.register("TX1001", "Nguyễn Văn An") == "Đã đăng ký TX1001: Nguyễn Văn An"
    assert reg.register(" tx1001 ", "Tên Khác") == "Mã đã tồn tại: TX1001"
    assert reg.lookup("TX1001") == "TX1001 | Nguyễn Văn An | Nghỉ"


def test_register_invalid_code():
    reg = DriverRegistry()
    for bad in ["", "TX", "TX123", "TX123456", "TX12a4", "AB1234"]:
        res = reg.register(bad, "Ai Đó")
        assert res.startswith("Mã không hợp lệ:")
    assert reg.count_available() == 0


def test_set_status_and_counter():
    reg = DriverRegistry()
    reg.register("TX1001", "Nguyễn Văn An")
    reg.register("TX1002", "Trần Thị Bình")
    assert reg.set_status("TX1001", "Sẵn sàng") == "TX1001: Sẵn sàng"
    assert reg.count_available() == 1
    assert reg.set_status("tx1001", "Sẵn sàng") == "TX1001: Sẵn sàng"
    assert reg.count_available() == 1
    assert reg.set_status("TX1002", "Sẵn sàng") == "TX1002: Sẵn sàng"
    assert reg.count_available() == 2
    assert reg.set_status("TX1002", "Đang chở khách") == "TX1002: Đang chở khách"
    assert reg.count_available() == 1
    assert reg.set_status("TX9999", "Sẵn sàng") == "Không có tài xế TX9999"
    assert reg.set_status("TX1001", "Bay") == "Trạng thái không hợp lệ: Bay"
    assert reg.count_available() == 1


def test_performance_100k_drivers():
    reg = DriverRegistry()
    start = time.perf_counter()
    n = 100_000
    for i in range(n):
        reg.register(f"TX{10000 + i}", f"Tài xế {i}")
    for i in range(0, n, 2):
        reg.set_status(f"TX{10000 + i}", "Sẵn sàng")
    for _ in range(n):
        assert reg.count_available() == n // 2
    elapsed = time.perf_counter() - start
    assert elapsed < 3.0, f"Quá chậm: {elapsed:.2f}s"
