# -*- coding: utf-8 -*-
"""Cấu hình. Chỉ cần sửa file này khi giao diện web thay đổi."""
from pathlib import Path

GOC = Path(__file__).resolve().parent

# ---- Thư mục dữ liệu ----
THU_MUC_ANH = GOC / "du_lieu" / "anh"            # 01.jpg ... 40.jpg (ảnh tham chiếu từ Higgsfield)
FILE_PROMPT = GOC / "du_lieu" / "prompts.txt"     # mỗi dòng 1 prompt; chỉ 1 dòng = dùng chung cho tất cả
FILE_CAPTION = GOC / "du_lieu" / "captions.txt"   # (tuỳ chọn) mỗi dòng 1 caption TikTok
THU_MUC_VIDEO = GOC / "ket_qua" / "video"
THU_MUC_HO_SO = GOC / "ho_so_trinh_duyet"         # mỗi tài khoản 1 hồ sơ, đăng nhập 1 lần là nhớ
FILE_TRANG_THAI = GOC / "ket_qua" / "trang_thai.json"

# ---- Trình duyệt ----
# "chrome" = dùng Google Chrome đã cài trên máy (ít bị nghi là bot hơn). None = Chromium của Playwright.
KENH_TRINH_DUYET = "chrome"
SO_LUONG_SONG_SONG_DOLA = 5      # số tài khoản Dola chạy cùng lúc
SO_LUONG_SONG_SONG_TAI = 3       # số video tải cùng lúc
SO_TAI_KHOAN_DOLA = 40           # tài khoản i dùng cho ảnh i (vòng lại nếu ít hơn số ảnh)

# ---- Dola ----
DOLA_URL = "https://www.dola.com/chat/"
# Nút chuyển sang chế độ tạo video (thử lần lượt, bỏ qua nếu không thấy)
DOLA_NUT_CHE_DO_VIDEO = ["Video generation", "Generate video", "Tạo video", "Video"]
DOLA_O_NHAP = ["textarea", "div[contenteditable='true']"]
DOLA_THOI_GIAN_CHO_VIDEO_PHUT = 20
# Cách lấy link để dán vào savevideoraw:
#   "share" = bấm nút Chia sẻ -> Sao chép liên kết, đọc clipboard
#   "url"   = link trang chat hiện tại
#   "src"   = link trực tiếp của file video
DOLA_CACH_LAY_LINK = "share"
DOLA_NUT_CHIA_SE = ["Share", "Chia sẻ"]
DOLA_NUT_SAO_CHEP = ["Copy link", "Sao chép liên kết", "Copy", "Sao chép"]

# ---- Trang tải video ----
TAI_URL = "https://savevideoraw.com/"
TAI_NUT = ["Download", "Tải xuống", "Tải video", "Tải"]

# ---- TikTok ----
TIKTOK_URL_DANG = "https://www.tiktok.com/tiktokstudio/upload?from=upload"
TIKTOK_GIO_BAT_DAU = "05:00"
TIKTOK_GIO_KET_THUC = "23:00"
TIKTOK_NGAY_DANG = None          # "2026-12-02"; None = ngày mai
TIKTOK_HASHTAG = ""              # vd "#fyp #xuhuong" — thêm vào cuối mọi caption
TIKTOK_NUT_LEN_LICH = ["Schedule", "Lên lịch"]
