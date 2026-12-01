# -*- coding: utf-8 -*-
"""
Tự động: ảnh + prompt -> video Dola (40 tài khoản) -> tải qua savevideoraw -> lên lịch TikTok.

  python chay.py dangnhap dola        # mở lần lượt 40 hồ sơ Dola để bạn đăng nhập (1 lần duy nhất)
  python chay.py dangnhap tiktok      # đăng nhập TikTok (1 lần)
  python chay.py lich                 # xem trước giờ đăng
  python chay.py dola [--chi 1,2]     # tạo video trên Dola
  python chay.py tai                  # tải video về ket_qua/video
  python chay.py tiktok               # lên lịch đăng
  python chay.py tatca                # chạy cả 3 bước
  python chay.py soi dola|tai|tiktok  # ghi lại cấu trúc trang (dùng khi web đổi giao diện)

Chạy lại lệnh nào cũng được: mục đã xong sẽ được bỏ qua (lưu trong ket_qua/trang_thai.json).
"""
import argparse
import asyncio
import datetime as dt
import json
import random
import re
import sys

from playwright.async_api import async_playwright, TimeoutError as PWTimeout

import cau_hinh as C

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

DUOI_ANH = (".jpg", ".jpeg", ".png", ".webp")


# ------------------------------------------------------------------ tiện ích
def log(ma, *a):
    print(f"[{dt.datetime.now():%H:%M:%S}] [{ma}]", *a, flush=True)


def doc_trang_thai():
    if C.FILE_TRANG_THAI.exists():
        return json.loads(C.FILE_TRANG_THAI.read_text(encoding="utf-8"))
    return {}


def ghi_trang_thai(tt):
    C.FILE_TRANG_THAI.parent.mkdir(parents=True, exist_ok=True)
    tmp = C.FILE_TRANG_THAI.with_suffix(".tmp")
    tmp.write_text(json.dumps(tt, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(C.FILE_TRANG_THAI)


def danh_sach_anh():
    anh = sorted(p for p in C.THU_MUC_ANH.glob("*") if p.suffix.lower() in DUOI_ANH)
    if not anh:
        sys.exit(f"Chưa có ảnh trong {C.THU_MUC_ANH}")
    return anh


def doc_dong(path):
    if not path.exists():
        return []
    return [d.strip() for d in path.read_text(encoding="utf-8").splitlines() if d.strip()]


def lay_theo_chi_so(ds, i):
    if not ds:
        return ""
    return ds[0] if len(ds) == 1 else ds[i % len(ds)]


async def nghi(a=0.6, b=1.6):
    await asyncio.sleep(random.uniform(a, b))


async def mo_ho_so(pw, ten, headless=False):
    thu_muc = C.THU_MUC_HO_SO / ten
    thu_muc.mkdir(parents=True, exist_ok=True)
    kw = dict(headless=headless, viewport={"width": 1280, "height": 860}, accept_downloads=True,
              args=["--disable-blink-features=AutomationControlled"])
    if C.KENH_TRINH_DUYET:
        kw["channel"] = C.KENH_TRINH_DUYET
    ctx = await pw.chromium.launch_persistent_context(str(thu_muc), **kw)
    try:
        await ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    except Exception:
        pass
    return ctx


async def bam_theo_chu(page, cac_chu, timeout=3000, role=None):
    """Bấm phần tử đầu tiên hiển thị có chữ khớp. Trả về True nếu bấm được."""
    for chu in cac_chu:
        cands = []
        if role:
            cands.append(page.get_by_role(role, name=chu, exact=False))
        cands += [page.get_by_role("button", name=chu, exact=False), page.get_by_text(chu, exact=True)]
        for loc in cands:
            try:
                el = loc.first
                await el.wait_for(state="visible", timeout=timeout)
                await el.click()
                return True
            except Exception:
                continue
    return False


async def phan_tu_dau_tien(page, selectors, timeout=15000):
    het = asyncio.get_event_loop().time() + timeout / 1000
    while asyncio.get_event_loop().time() < het:
        for s in selectors:
            loc = page.locator(s)
            n = await loc.count()
            for k in range(n - 1, -1, -1):  # ưu tiên phần tử cuối (ô nhập chat thường ở cuối)
                if await loc.nth(k).is_visible():
                    return loc.nth(k)
        await asyncio.sleep(0.5)
    raise PWTimeout(f"Không thấy phần tử: {selectors}")


# ------------------------------------------------------------------ đăng nhập
async def dang_nhap(loai):
    async with async_playwright() as pw:
        if loai == "tiktok":
            ds = [("tiktok", "https://www.tiktok.com/login")]
        else:
            ds = [(f"dola_{i:02d}", C.DOLA_URL) for i in range(1, C.SO_TAI_KHOAN_DOLA + 1)]
        for ten, url in ds:
            log(ten, "Đăng nhập trong cửa sổ vừa mở, xong thì ĐÓNG cửa sổ để sang tài khoản tiếp theo.")
            ctx = await mo_ho_so(pw, ten)
            page = ctx.pages[0] if ctx.pages else await ctx.new_page()
            await page.goto(url)
            dong = asyncio.Event()
            ctx.on("close", lambda *_: dong.set())
            await dong.wait()


# ------------------------------------------------------------------ bước 1: Dola
async def lay_link_dola(page, video):
    if C.DOLA_CACH_LAY_LINK == "src":
        return await video.get_attribute("src")
    if C.DOLA_CACH_LAY_LINK == "share":
        try:
            await video.hover()
            await nghi(0.5, 1)
            await page.evaluate("navigator.clipboard.writeText('')")
            if await bam_theo_chu(page, C.DOLA_NUT_CHIA_SE):
                await nghi(1, 2)
                await bam_theo_chu(page, C.DOLA_NUT_SAO_CHEP)
                await nghi(0.8, 1.5)
                link = (await page.evaluate("navigator.clipboard.readText()")).strip()
                if link.startswith("http"):
                    return link
                # Link có thể nằm sẵn trong ô input của hộp thoại chia sẻ
                for o in await page.locator("input").all():
                    v = (await o.input_value() or "").strip()
                    if v.startswith("http"):
                        return v
        except Exception as e:
            log("dola", "Không lấy được link chia sẻ, dùng link trang:", e)
    return page.url


async def mot_video_dola(pw, i, anh, prompt, tt, khoa):
    ma = f"{i + 1:02d}"
    ten_ho_so = f"dola_{(i % C.SO_TAI_KHOAN_DOLA) + 1:02d}"
    ctx = await mo_ho_so(pw, ten_ho_so)
    try:
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        await page.goto(C.DOLA_URL, wait_until="domcontentloaded")
        await nghi(3, 5)
        if "login" in page.url.lower():
            raise RuntimeError(f"{ten_ho_so} chưa đăng nhập")
        await bam_theo_chu(page, C.DOLA_NUT_CHE_DO_VIDEO, timeout=1500)
        await nghi()
        so_video_truoc = await page.locator("video").count()

        await page.locator("input[type='file']").first.set_input_files(str(anh))
        log(ma, "đã gửi ảnh", anh.name)
        await nghi(4, 7)  # chờ ảnh tải lên

        o = await phan_tu_dau_tien(page, C.DOLA_O_NHAP)
        await o.click()
        if await o.evaluate("e => e.tagName") == "TEXTAREA":
            await o.fill(prompt)
        else:
            await page.keyboard.insert_text(prompt)
        await nghi()
        await page.keyboard.press("Enter")
        log(ma, "đã gửi prompt, chờ video...")

        het = asyncio.get_event_loop().time() + C.DOLA_THOI_GIAN_CHO_VIDEO_PHUT * 60
        video = None
        while asyncio.get_event_loop().time() < het:
            vs = page.locator("video")
            if await vs.count() > so_video_truoc:
                v = vs.last
                src = await v.evaluate("e => e.currentSrc || e.src || (e.querySelector('source')||{}).src || ''")
                if src:
                    video = v
                    break
            await asyncio.sleep(10)
        if not video:
            await page.screenshot(path=str(C.THU_MUC_VIDEO.parent / f"loi_dola_{ma}.png"))
            raise RuntimeError("hết thời gian chờ video")
        await nghi(2, 3)
        link = await lay_link_dola(page, video)
        async with khoa:
            tt.setdefault(ma, {}).update(anh=anh.name, tai_khoan=ten_ho_so, link=link)
            ghi_trang_thai(tt)
        log(ma, "xong:", link)
    except Exception as e:
        log(ma, "LỖI:", e)
    finally:
        await ctx.close()


async def buoc_dola(chi=None):
    anh = danh_sach_anh()
    prompts = doc_dong(C.FILE_PROMPT)
    if not prompts:
        sys.exit(f"Chưa có prompt trong {C.FILE_PROMPT}")
    C.THU_MUC_VIDEO.mkdir(parents=True, exist_ok=True)
    tt, khoa = doc_trang_thai(), asyncio.Lock()
    sem = asyncio.Semaphore(C.SO_LUONG_SONG_SONG_DOLA)
    viec = [i for i in range(len(anh)) if (not chi or i + 1 in chi) and not tt.get(f"{i + 1:02d}", {}).get("link")]
    log("dola", f"{len(viec)} video cần tạo")

    async with async_playwright() as pw:
        async def chay(i):
            async with sem:
                await mot_video_dola(pw, i, anh[i], lay_theo_chi_so(prompts, i), tt, khoa)
        await asyncio.gather(*(chay(i) for i in viec))


# ------------------------------------------------------------------ bước 2: tải video
async def mot_video_tai(browser, ma, link, tt, khoa):
    ctx = await browser.new_context(accept_downloads=True)
    dich = C.THU_MUC_VIDEO / f"{ma}.mp4"
    page = await ctx.new_page()
    try:
        await page.goto(C.TAI_URL, wait_until="domcontentloaded")
        o = await phan_tu_dau_tien(page, ["input[type='url']", "input[type='text']", "input:not([type])", "textarea"])
        await o.fill(link)
        await nghi()
        if not await bam_theo_chu(page, C.TAI_NUT, timeout=2000):
            await o.press("Enter")

        href = None
        het = asyncio.get_event_loop().time() + 120
        while asyncio.get_event_loop().time() < het and not href:
            await asyncio.sleep(2)
            for a in await page.locator("a[href]").all():
                h = await a.get_attribute("href") or ""
                if (".mp4" in h or await a.get_attribute("download") is not None) and h.startswith("http"):
                    href = h
                    break
        if href:
            r = await ctx.request.get(href, timeout=300000)
            dich.write_bytes(await r.body())
        else:  # thử bấm nút tải cuối cùng và bắt sự kiện download
            async with page.expect_download(timeout=120000) as d:
                await page.get_by_text(re.compile("download|tải", re.I)).last.click()
            await (await d.value).save_as(dich)

        if not dich.exists() or dich.stat().st_size < 100_000:
            raise RuntimeError("file tải về quá nhỏ / không phải video")
        async with khoa:
            tt[ma]["video"] = str(dich)
            ghi_trang_thai(tt)
        log(ma, "đã tải", dich.name, f"{dich.stat().st_size // 1024} KB")
    except Exception as e:
        await page.screenshot(path=str(C.THU_MUC_VIDEO.parent / f"loi_tai_{ma}.png"))
        log(ma, "LỖI tải:", e)
    finally:
        await ctx.close()


async def buoc_tai():
    C.THU_MUC_VIDEO.mkdir(parents=True, exist_ok=True)
    tt, khoa = doc_trang_thai(), asyncio.Lock()
    viec = [(m, v["link"]) for m, v in sorted(tt.items()) if v.get("link") and not v.get("video")]
    log("tai", f"{len(viec)} video cần tải")
    sem = asyncio.Semaphore(C.SO_LUONG_SONG_SONG_TAI)
    async with async_playwright() as pw:
        kw = {"channel": C.KENH_TRINH_DUYET} if C.KENH_TRINH_DUYET else {}
        browser = await pw.chromium.launch(headless=False, **kw)

        async def chay(m, l):
            async with sem:
                await mot_video_tai(browser, m, l, tt, khoa)
        await asyncio.gather(*(chay(m, l) for m, l in viec))
        await browser.close()


# ------------------------------------------------------------------ bước 3: TikTok
def tinh_lich(n):
    ngay = (dt.date.fromisoformat(C.TIKTOK_NGAY_DANG) if C.TIKTOK_NGAY_DANG
            else dt.date.today() + dt.timedelta(days=1))
    h1, m1 = map(int, C.TIKTOK_GIO_BAT_DAU.split(":"))
    h2, m2 = map(int, C.TIKTOK_GIO_KET_THUC.split(":"))
    bd = dt.datetime.combine(ngay, dt.time(h1, m1))
    tong = (h2 * 60 + m2) - (h1 * 60 + m1)
    buoc = tong / (n - 1) if n > 1 else 0
    lich = []
    for k in range(n):
        phut = round(k * buoc / 5) * 5  # TikTok chỉ cho chọn phút chia hết cho 5
        lich.append(bd + dt.timedelta(minutes=phut))
    return lich


async def chon_ngay_gio(page, t):
    # Ô giờ (giá trị dạng HH:MM) và ô ngày (YYYY-MM-DD)
    o_gio, o_ngay = None, None
    for o in await page.locator("input").all():
        v = (await o.input_value() or "").strip()
        if re.fullmatch(r"\d{2}:\d{2}", v):
            o_gio = o
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            o_ngay = o
    if not o_gio or not o_ngay:
        raise RuntimeError("không thấy ô chọn ngày/giờ")

    # Ngày
    await o_ngay.click()
    await nghi(0.5, 1)
    # Lịch mở ở tháng của ngày đang chọn; sang tháng sau thì bấm mũi tên "tiếp" (tối đa 1 lần vì TikTok chỉ cho 10 ngày)
    hien = dt.date.fromisoformat(await o_ngay.input_value())
    if (t.year, t.month) != (hien.year, hien.month):
        await page.locator("[class*='arrow'], [class*='next']").last.click()
        await nghi(0.3, 0.6)
    o_ngay_lich = page.locator("[class*='day'][class*='valid'], [class*='calendar'] span").filter(
        has_text=re.compile(rf"^{t.day}$"))
    await o_ngay_lich.first.click()
    await nghi(0.5, 1)

    # Giờ: popup có 2 cột (giờ, phút)
    await o_gio.click()
    await nghi(0.5, 1)
    tuy_chon = page.locator("[class*='timer-option'], [class*='time-picker'] [class*='option'], [class*='picker'] li")
    gio = tuy_chon.filter(has_text=re.compile(rf"^{t:%H}$"))
    await gio.first.scroll_into_view_if_needed()
    await gio.first.click()
    await nghi(0.3, 0.6)
    phut = tuy_chon.filter(has_text=re.compile(rf"^{t:%M}$"))
    await phut.last.scroll_into_view_if_needed()
    await phut.last.click()
    await nghi(0.5, 1)
    gt = f"{await o_ngay.input_value()} {await o_gio.input_value()}"
    if gt != t.strftime("%Y-%m-%d %H:%M"):
        raise RuntimeError(f"chọn sai thời gian: {gt}")


async def buoc_tiktok():
    tt = doc_trang_thai()
    tat_ca = [m for m, v in sorted(tt.items()) if v.get("video")]
    lich = dict(zip(tat_ca, tinh_lich(len(tat_ca))))
    viec = [m for m in tat_ca if not tt[m].get("tiktok")]
    captions = doc_dong(C.FILE_CAPTION)
    log("tiktok", f"{len(viec)} video cần lên lịch")
    async with async_playwright() as pw:
        ctx = await mo_ho_so(pw, "tiktok")
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        for m in viec:
            t = lich[m]
            if t < dt.datetime.now() + dt.timedelta(minutes=20):
                log(m, "bỏ qua: giờ đăng đã quá gần/đã qua", t)
                continue
            try:
                await page.goto(C.TIKTOK_URL_DANG, wait_until="domcontentloaded")
                await page.locator("input[type='file']").first.set_input_files(tt[m]["video"])
                log(m, "đang tải lên TikTok...")
                o = await phan_tu_dau_tien(page, ["div[contenteditable='true']"], timeout=120000)
                cap = (lay_theo_chi_so(captions, int(m) - 1) + " " + C.TIKTOK_HASHTAG).strip()
                if cap:
                    await o.click()
                    await page.keyboard.press("Control+A")
                    await page.keyboard.press("Backspace")
                    await page.keyboard.insert_text(cap)
                await nghi()
                # chờ tải lên xong (nút đăng hết bị khoá)
                nut = page.locator("[data-e2e='post_video_button'], button:has-text('Post'), button:has-text('Đăng')").first
                await page.wait_for_function("b => !b.disabled && b.getAttribute('aria-disabled') !== 'true'",
                                             arg=await nut.element_handle(), timeout=300000)
                await bam_theo_chu(page, C.TIKTOK_NUT_LEN_LICH, role="radio")
                await nghi(1, 2)
                await chon_ngay_gio(page, t)
                await nut.click()
                await page.wait_for_url(re.compile("content|manage"), timeout=60000)
                tt[m]["tiktok"] = t.strftime("%Y-%m-%d %H:%M")
                ghi_trang_thai(tt)
                log(m, "đã lên lịch", tt[m]["tiktok"])
                await nghi(5, 10)
            except Exception as e:
                await page.screenshot(path=str(C.THU_MUC_VIDEO.parent / f"loi_tiktok_{m}.png"))
                log(m, "LỖI TikTok:", e)
        await ctx.close()


# ------------------------------------------------------------------ soi trang (hiệu chỉnh)
async def soi(loai):
    url = {"dola": C.DOLA_URL, "tai": C.TAI_URL, "tiktok": C.TIKTOK_URL_DANG}[loai]
    ten = {"dola": "dola_01", "tai": "soi_tai", "tiktok": "tiktok"}[loai]
    async with async_playwright() as pw:
        ctx = await mo_ho_so(pw, ten)
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        await page.goto(url)
        input("Thao tác tới màn hình cần soi rồi nhấn Enter ở đây...")
        js = """() => [...document.querySelectorAll('input,textarea,button,video,a,[role],[contenteditable=true],[data-e2e]')]
          .filter(e => e.offsetParent !== null || e.tagName==='INPUT')
          .map(e => [e.tagName, e.type||'', e.getAttribute('role')||'', e.getAttribute('data-e2e')||'',
                     (e.className||'').toString().slice(0,50), e.getAttribute('aria-label')||'',
                     e.getAttribute('placeholder')||'', (e.value||'').toString().slice(0,30),
                     (e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,40)].join(' | '))"""
        ds = await page.evaluate(js)
        ra = C.GOC / "ket_qua" / f"soi_{loai}.txt"
        ra.parent.mkdir(parents=True, exist_ok=True)
        ra.write_text(page.url + "\n" + "\n".join(ds), encoding="utf-8")
        await page.screenshot(path=str(ra.with_suffix(".png")))
        log("soi", "đã lưu", ra)
        await ctx.close()


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["dangnhap", "lich", "dola", "tai", "tiktok", "tatca", "soi"])
    ap.add_argument("loai", nargs="?", default="dola")
    ap.add_argument("--chi", help="chỉ chạy các số này, vd 1,2")
    a = ap.parse_args()
    chi = {int(x) for x in a.chi.split(",")} if a.chi else None

    if a.lenh == "dangnhap":
        asyncio.run(dang_nhap(a.loai))
    elif a.lenh == "soi":
        asyncio.run(soi(a.loai))
    elif a.lenh == "lich":
        for k, t in enumerate(tinh_lich(len(danh_sach_anh())), 1):
            print(f"{k:02d}  {t:%Y-%m-%d %H:%M}")
    else:
        if a.lenh in ("dola", "tatca"):
            asyncio.run(buoc_dola(chi))
        if a.lenh in ("tai", "tatca"):
            asyncio.run(buoc_tai())
        if a.lenh in ("tiktok", "tatca"):
            asyncio.run(buoc_tiktok())


if __name__ == "__main__":
    main()
