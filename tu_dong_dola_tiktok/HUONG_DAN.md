# Tự động Dola → tải video → lên lịch TikTok

## Cài đặt (1 lần, trên PC Windows)
1. Cài Python 3.10+ (tick "Add to PATH") và Google Chrome.
2. Mở CMD trong thư mục này:
   ```
   pip install -r requirements.txt
   python -m playwright install chromium
   ```
3. Đăng nhập (1 lần, trình duyệt nhớ lại):
   ```
   python chay.py dangnhap dola      # mở lần lượt 40 cửa sổ: đăng nhập xong thì đóng cửa sổ
   python chay.py dangnhap tiktok
   ```

## Mỗi đợt
1. Bỏ 40 ảnh tham chiếu vào `du_lieu/anh/` (đặt tên 01.jpg … 40.jpg).
2. Dán prompt vào `du_lieu/prompts.txt` (mỗi dòng 1 prompt; 1 dòng = dùng chung).
3. (Tuỳ chọn) caption TikTok vào `du_lieu/captions.txt`.
4. Xem trước lịch: `python chay.py lich`
5. Chạy thử 2 video: `python chay.py dola --chi 1,2` → `python chay.py tai` → `python chay.py tiktok`
6. Ổn thì chạy hết: `python chay.py tatca`

- Lịch: 05:00–23:00 ngày mai, chia đều (40 video ≈ 27–28 phút/video). Đổi trong `cau_hinh.py`.
- Chạy lại lệnh bất kỳ lúc nào: mục đã xong được bỏ qua (`ket_qua/trang_thai.json`).
- Lỗi sẽ chụp màn hình vào `ket_qua/loi_*.png`.
- Web đổi giao diện: `python chay.py soi dola` (hoặc `tai`, `tiktok`) rồi gửi file `ket_qua/soi_*.txt` cho Claude để sửa `cau_hinh.py`.
