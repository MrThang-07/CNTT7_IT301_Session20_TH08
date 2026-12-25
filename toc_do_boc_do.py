"""Tốc độ bốc dỡ nhỏ nhất ở cảng Gemadept: hai giải pháp cùng kết quả (thử lần lượt, tìm nhị phân trên đáp án), đo so sánh."""
import random
import re
import timeit


def make_ships():
    """Có sẵn. Dữ liệu mẫu: các tàu chờ cập bến theo thứ tự, mỗi tàu là (mã tàu, số container)."""
    return [("GMD01", 340), ("GMD02", 125), ("GMD03", 610), ("GMD04", 90), ("GMD05", 455)]


def hours_needed(ships, speed):
    """Có sẵn. Tổng số giờ khi bốc dỡ speed container mỗi giờ: mỗi tàu cần ceil(container / speed) giờ, các tàu làm lần lượt."""
    return sum((count + speed - 1) // speed for _, count in ships)


def check_hours(text):
    """Có sẵn. Số giờ là số nguyên từ 1 đến 10000; trả int."""
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= 10000:
        raise ValueError("Số giờ phải là số nguyên từ 1 đến 10000")
    return int(t)


def check_feasible(ships, hours):
    """Báo lỗi khi không có tàu, hoặc khi số giờ ít hơn số tàu (mỗi tàu cần ít nhất 1 giờ)."""
    if not ships:
        raise ValueError("Chưa có tàu nào")
    if hours < len(ships):  # mỗi tàu cần ít nhất 1 giờ
        raise ValueError("Không thể xong %d tàu trong %d giờ" % (len(ships), hours))


def min_speed_v1(ships, hours):
    """Giải pháp 1: thử speed = 1, 2, 3, ... đến khi kịp; trả (speed nhỏ nhất, số lần gọi hours_needed)."""
    check_feasible(ships, hours)
    speed, calls = 1, 0
    while True:
        calls += 1
        if hours_needed(ships, speed) <= hours:  # tốc độ đầu tiên kịp chính là nhỏ nhất
            return speed, calls
        speed += 1


def min_speed_v2(ships, hours):
    """Giải pháp 2: cùng kết quả; tìm nhị phân trên đoạn tốc độ [1, số container lớn nhất của một tàu].

    Tốc độ càng lớn thì số giờ càng ít (đơn điệu), nên tìm vị trí đầu tiên "kịp". Trả (speed, số lần gọi hours_needed).
    """
    check_feasible(ships, hours)
    low, high = 1, max(count for _, count in ships)
    best, calls = high, 0  # bất biến: best luôn là tốc độ kịp (high ban đầu kịp vì mỗi tàu 1 giờ)
    while low <= high:
        mid = (low + high) // 2
        calls += 1
        if hours_needed(ships, mid) <= hours:
            best = mid  # mid kịp: ghi nhận, thử tìm tốc độ nhỏ hơn
            high = mid - 1
        else:
            low = mid + 1  # mid không kịp: mọi tốc độ nhỏ hơn mid cũng không kịp
    return best, calls


def choose(which):
    """Trả hàm của giải pháp which ("1" hoặc "2")."""
    key = which.strip()
    if key == "1":
        return min_speed_v1
    if key == "2":
        return min_speed_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def add_ship(ships, code, count_text):
    """Thêm tàu vào cuối hàng chờ: mã GMD + 2 chữ số không trùng, số container nguyên 1 đến 5000; trả mã."""
    code = code.strip().upper()
    if not re.fullmatch(r"GMD[0-9]{2}", code):
        raise ValueError("Mã tàu phải có dạng GMD và 2 chữ số")
    if any(ship[0] == code for ship in ships):
        raise ValueError("Mã tàu đã có: " + code)
    text = count_text.strip()
    if not (text.isascii() and text.isdigit()) or not 1 <= int(text) <= 5000:
        raise ValueError("Số container phải là số nguyên từ 1 đến 5000")
    ships.append((code, int(text)))
    return code


def fake_ships(rng, count):
    """Có sẵn. count tàu giả, mỗi tàu 1 đến 5000 container."""
    return [("T%05d" % k, rng.randint(1, 5000)) for k in range(count)]


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, lần kiểm tra 1, lần kiểm tra 2); số giờ = 3n; hạt giống 20."""
    rows = []
    rng = random.Random(20)
    for n in sizes:
        ships = fake_ships(rng, n)
        hours = 3 * n
        ms1 = min(timeit.repeat(lambda: min_speed_v1(ships, hours), number=1, repeat=3)) * 1000
        ms2 = min(timeit.repeat(lambda: min_speed_v2(ships, hours), number=1, repeat=3)) * 1000
        rows.append((n, ms1, ms2, min_speed_v1(ships, hours)[1], min_speed_v2(ships, hours)[1]))
    return rows
