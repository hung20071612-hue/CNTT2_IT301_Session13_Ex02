"""Điểm đánh giá trung bình của tài xế Xanh SM và cảnh báo tài xế cần nhắc nhở."""


def normalize(code):
    """Có sẵn. Mã tài xế chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def is_valid_stars(stars):
    """Có sẵn. Số sao hợp lệ: số nguyên từ 1 đến 5."""
    return isinstance(stars, int) and 1 <= stars <= 5


def averages_v1(ratings, drivers):
    """Giải pháp 1: dict tài xế -> (trung bình làm tròn 2 chữ số, số đánh giá hợp lệ); chưa có đánh giá thì (None, 0).

    Ý tưởng: với từng tài xế trong drivers, duyệt lại toàn bộ ratings để tính tổng sao và số đánh giá hợp lệ.
    Độ phức tạp: thời gian O(k * n), bộ nhớ phụ O(k) với k = len(drivers), n = len(ratings).
    """
    ket_qua = {}
    for tai_xe_goc in drivers:
        ma_tai_xe = normalize(tai_xe_goc)
        if ma_tai_xe in ket_qua:
            continue
        tong_sao = 0
        so_danh_gia = 0
        for ma_goc, so_sao in ratings:
            if normalize(ma_goc) == ma_tai_xe and is_valid_stars(so_sao):
                tong_sao += so_sao
                so_danh_gia += 1
        if so_danh_gia > 0:
            ket_qua[ma_tai_xe] = (round(tong_sao / so_danh_gia, 2), so_danh_gia)
        else:
            ket_qua[ma_tai_xe] = (None, 0)
    return ket_qua


def averages_v2(ratings, drivers):
    """Giải pháp 2: cùng kết quả với giải pháp 1.

    Ý tưởng: dùng dict bảng băm lưu [tổng sao, số đánh giá hợp lệ] cho các tài xế trong drivers,
    sau đó duyệt ratings đúng một lượt để cộng dồn.
    Độ phức tạp: thời gian O(k + n) trung bình, bộ nhớ phụ O(k) với k = len(drivers), n = len(ratings).
    """
    # Tạo sẵn mục thống kê theo đúng thứ tự drivers để tra cứu O(1) trung bình
    thong_ke = {}
    for tai_xe_goc in drivers:
        ma_tai_xe = normalize(tai_xe_goc)
        if ma_tai_xe not in thong_ke:
            thong_ke[ma_tai_xe] = [0, 0]

    for ma_goc, so_sao in ratings:
        ma_tai_xe = normalize(ma_goc)
        if ma_tai_xe in thong_ke and is_valid_stars(so_sao):
            thong_ke[ma_tai_xe][0] += so_sao
            thong_ke[ma_tai_xe][1] += 1

    ket_qua = {}
    for ma_tai_xe, (tong_sao, so_danh_gia) in thong_ke.items():
        if so_danh_gia > 0:
            ket_qua[ma_tai_xe] = (round(tong_sao / so_danh_gia, 2), so_danh_gia)
        else:
            ket_qua[ma_tai_xe] = (None, 0)
    return ket_qua


def warning_lines(ratings, drivers, threshold):
    """Dòng cảnh báo cho tài xế có ít nhất 3 đánh giá hợp lệ và trung bình dưới threshold.

    Ý tưởng: dùng averages_v2 tính điểm trung bình trong O(k + n) trung bình rồi lọc tài xế cần nhắc nhở.
    Độ phức tạp: thời gian O(k + n) trung bình, bộ nhớ phụ O(k) với k = len(drivers), n = len(ratings).
    """
    diem_tb = averages_v2(ratings, drivers)
    canh_bao = []
    for ma_tai_xe, (trung_binh, so_danh_gia) in diem_tb.items():
        if so_danh_gia >= 3 and trung_binh < threshold:
            canh_bao.append(f"{ma_tai_xe}: {trung_binh} sao ({so_danh_gia} đánh giá) - cần nhắc nhở")
    if not canh_bao:
        return ["Không có tài xế cần nhắc nhở"]
    return canh_bao


if __name__ == "__main__":
    ratings = [("TX1001", 5), ("TX1002", 3), ("tx1001 ", 4), ("TX1003", 4), ("TX1002", 4), ("TX1002", 3),
               ("TX1003", 6), ("TX1003", 3), ("TX1002", 0), ("TX1009", 5), ("TX1003", 4), ("TX1001", 5)]
    drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]
    print(averages_v2(ratings, drivers))
    for line in warning_lines(ratings, drivers, 3.8):
        print(line)
    print(averages_v1(ratings, drivers) == averages_v2(ratings, drivers))
