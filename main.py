"""Chương trình menu dòng lệnh tính tốc độ bốc dỡ Gemadept. Chạy: python main.py"""
from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_ships(ships):
    """In từng tàu trong hàng chờ."""
    if not ships:
        print("Chưa có tàu nào")
    for code, count in ships:
        print("%s | %d container" % (code, count))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    ships = make_ships()
    current = "2"  # giải pháp đang dùng
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "1":
                show_ships(ships)
            elif choice == "2":
                code = input("Mã tàu: ")
                count_text = input("Số container: ")
                print("Đã thêm", add_ship(ships, code, count_text))
            elif choice == "3":
                print("1. Thử lần lượt")
                print("2. Tìm nhị phân trên tốc độ")
                pick = input("Chọn giải pháp (1-2): ")
                choose(pick)  # chỉ để kiểm tra, sai thì báo lỗi
                current = pick.strip()
                print("Đang dùng giải pháp", current)
            elif choice == "4":
                hours = check_hours(input("Số giờ cho phép: "))
                speed, calls = choose(current)(ships, hours)
                for code, count in ships:
                    print("%s | %d container | %d giờ" % (code, count, (count + speed - 1) // speed))
                print("Tốc độ nhỏ nhất: %d container/giờ, tổng %d/%d giờ" % (speed, hours_needed(ships, speed), hours))
                print("Giải pháp %s: %d lần kiểm tra" % (current, calls))
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
                for n, ms1, ms2, calls1, calls2 in benchmark():
                    print("%d | %.1f | %.1f | %d | %d" % (n, ms1, ms2, calls1, calls2))
            elif choice == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print("Lỗi:", error)
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break


if __name__ == "__main__":
    main()
