---
name: "thay-set-do-be-lon"
description: "Thay set đồ cho ảnh gốc cố định bé lớn (bé gái ~3 tuổi đứng trước ghế gỗ nệm be, cây xanh, sàn gạch, mặt che đen) bằng Higgsfield Nano Banana 3: người dùng gửi một hay nhiều ảnh set đồ trẻ em cỡ 2–6 tuổi → mỗi ảnh ra một ảnh bé mặc set đó, giới tính và cỡ bé đúng theo set, phụ kiện chỉ thêm khi set thiếu. Dùng khi người dùng nói 'thay set đồ bé lớn' hoặc gửi ảnh đồ trẻ em từ 2 tuổi trở lên."
---

# Thay set đồ bé lớn (Higgsfield, bản tiết kiệm token)

Mỗi ảnh set đồ → một ảnh: bé trong ảnh gốc mặc set đó, giữ nguyên bối cảnh và dáng đứng. Không hỏi lại khi đầu vào rõ. Làm ít lượt gọi nhất, viết ít nhất: không giải thích, không tường thuật giữa các bước. Hai điều khách soi kỹ nhất: **vải đúng mẫu** và **hình in/thêu/chữ đúng mẫu**.

Phân biệt với skill `thay-set-do-be` (bé nhỏ ngồi sofa đen, tối đa 18 tháng): skill này dành cho đồ **từ 2 tuổi trở lên** (bé đứng). Người dùng gọi "bé lớn" thì luôn dùng skill này.

## Cấu hình cố định

- **Ảnh gốc đã có sẵn trên Higgsfield, KHÔNG tải lại**: `media_id` = `a8d39ee0-f90a-4aa0-8283-1f653a30dedf`. Chỉ khi Higgsfield báo media không tồn tại mới tải lại `assets/anh-goc.png` rồi dùng media_id mới.
- Ảnh gốc: bé gái ~3 tuổi, đứng thẳng chính giữa, hai chân khép, hai tay cầm quai túi trước bụng; tóc mái bằng, tóc dài tết một bím vắt vai phải (bên trái ảnh); mặt có mảng che đen. Nền: chậu cây lá xanh lớn phía sau, ghế băng gỗ nâu đỏ có nệm be, cột/chậu trắng bên phải, cây lá tròn góc phải, sàn gạch xám trắng bóng. Khung dọc 9:16 (941×1672).
- Đồ gốc (luôn bỏ hết): áo dài voan trắng kem mỏng thêu hoa bướm vàng kem và xanh dương, viền xanh dương ở cổ và tay áo; quần ống rộng xanh dương nhạt; băng đô bản to xanh dương nhạt; túi rút satin kem quai hạt ngọc trai; giày búp bê kem có nơ.
- Model: `nano_banana_3`, `resolution: "2k"`, `aspect_ratio: "9:16"`, `count: 1`, role `image_references`. Thứ tự `medias`: ảnh gốc, ảnh set đồ, ảnh cận cảnh hình in (nếu có). Không dùng model khác.
- Công cụ (nạp bằng ToolSearch `higgsfield` nếu chưa có): `media_upload`, `media_confirm`, `generate_image_batch`, `jobs_wait`.
- Không gửi `use_unlim`. Hết tín dụng → gọi `show_plans_and_credits`, báo một câu rồi dừng.

## Bước 1 — Cắt và tải lên (1 lệnh shell + 3 lượt gọi)

Đánh số ảnh 1, 2, 3… theo thứ tự gửi. Loại ngay ảnh không phải đồ trẻ em kín đáo hoặc đồ hóa trang nhân vật có bản quyền (đồ hình thú chung chung thì làm bình thường).

Một lệnh Python duy nhất cho cả loạt:
- Ảnh chụp màn hình điện thoại: cắt bỏ khung đen, giữ dải hàng sáng (trung bình > 40) liền nhau dài nhất → `crop/NN.jpg`. Kích thước thật của ảnh có thể khác cỡ hiển thị: tính tọa độ theo tỉ lệ.
- **Chỉ khi đồ có chữ hoặc hình in/thêu nhân vật** (không cần với họa tiết lặp như hoa, kẻ): cắt vùng hình in → `print/NN.jpg`, cạnh dài khoảng 1000px.

Rồi: `media_upload` một lần với mọi file → PUT tất cả trong **một** lệnh curl (in mã HTTP, phải 200) → `media_confirm` một lần. PUT bị 403 thì báo thêm `upload.higgsfield.ai`, `d2ol7oe51mr4n9.cloudfront.net`, `d8j0ntlcm91z4.cloudfront.net` vào tên miền được phép, hoặc dùng `media_upload_widget`.

## Bước 2 — Phân tích ngắn (chỉ trong đầu, không viết ra cho người dùng)

Với mỗi ảnh xác định: các món đồ, màu chính xác, chi tiết (cổ, cúc/khóa, bo, viền, tay áo, độ dài áo/váy/quần), hình in/thêu và **chữ chép đúng từng ký tự**, thứ cần bỏ qua (móc treo, ma-nơ-canh, watermark, màu khác), món còn thiếu. Mỗi ảnh một prompt riêng, không dùng prompt chung có câu điều kiện.

- **Giới tính — bắt buộc đúng với quần áo**: đồ nữ → **bé gái** (váy, đầm, áo dài nữ, bèo, nơ, ren, hồng/tím pastel, kiểu dáng nữ) — giữ tóc mái và bím tết như ảnh gốc, hoặc kiểu tóc theo ảnh mẫu nếu ảnh mẫu có. Đồ nam → **bé trai** (áo sơ mi/gile nam, quần short, khủng long, xe, khẩu hiệu nam) — **tóc ngắn bé trai, bỏ bím tết và tóc mái dài**. Đồ unisex thật sự → bé gái như ảnh gốc. Ghi rõ "little girl"/"little boy" trong prompt.
- **Cỡ bé — theo đúng size set đồ**: size ghi trên ảnh/nhãn (2Y, 3Y, 100cm, size 9, 12kg…) → bé đang mặc trong ảnh mẫu → độ dài/độ rộng của đồ. Không rõ thì ~3 tuổi như ảnh gốc. Khoảng **2–6 tuổi**: đồ cỡ dưới 2 tuổi vẽ bé 2 tuổi (gợi ý dùng skill `thay-set-do-be` nếu đồ là body/sơ sinh); đồ trên 6 tuổi vẽ bé 6 tuổi. Bé nhỏ thì người thấp, đầu đến khoảng giữa lưng ghế; bé lớn thì cao hơn tương ứng, vẫn đứng cùng chỗ, chân chạm sàn cùng vị trí. Dáng trẻ con tự nhiên, đồ vừa người, không rộng thùng thình, không chật. Không trang điểm, không trang sức người lớn.
- **Tay và túi**: set có túi → bé cầm quai túi trước bụng như ảnh gốc. Set không có túi → bé hai tay đan nhẹ trước bụng, cùng vị trí tay như ảnh gốc, **không còn túi ngọc trai gốc**.
- **Phụ kiện**: nếu ảnh set đồ **đã có** phụ kiện (mũ, băng đô, kẹp/nơ tóc, khăn, túi, giày, vớ…) thì chỉ dùng đúng các món đó, **không thêm** gì. Nếu set **không có** phụ kiện thì tự thêm 1–2 món hợp set (bé gái: băng đô/kẹp nơ tóc và giày; bé trai: giày, có thể mũ), ghi cụ thể loại và màu, màu lấy từ set hoặc trung tính, hợp phong cách (áo dài → băng đô/mấn và giày búp bê; đồ đi chơi → giày thể thao/sandal…), không tranh nổi bật với món chính. Băng đô xanh, túi ngọc trai và giày búp bê nơ kem của ảnh gốc luôn bị bỏ, không tái dùng. Mũ/băng đô không che mảng che mặt. Thiếu quần/váy trong thì tự thêm đơn giản hợp tông (áo dài luôn có quần ống rộng).
- **Bé KHÔNG BAO GIỜ để chân trần.** Set không có giày/dép thì luôn thêm giày hợp set (màu lấy từ set hoặc trắng/kem/trung tính). Đây là ngoại lệ duy nhất của luật "set có phụ kiện thì không thêm".
- **Áo khoác/gile/cardigan/bộ có khóa hay cúc: mặc đúng như ảnh mẫu** (cài kín hay để mở). Để mở thì áo trong lấy từ ảnh mẫu, không có thì tự thêm áo trong đơn giản hợp tông. Mũ liền theo ảnh mẫu (trùm/hạ); áo có mũ liền thì không thêm mũ rời.
- Áo rời bỏ ngoài quần ("untucked") trừ khi ảnh mẫu sơ vin hoặc là set đồ công sở/sơ mi bé trai đóng thùng trong ảnh mẫu.
- **Không ghi tên chất liệu vải ở bất kỳ đâu trong prompt** (voan, organza, nỉ, len, nhung, lụa, satin, knit…): AI vẽ theo chữ thay vì theo ảnh. Độ trong/mỏng thì chỉ ghi "see-through like image 2" nếu ảnh mẫu đúng là trong.

## Bước 3 — Prompt (tiếng Anh) và gửi

Chỉ phần [ ] thay đổi, phần còn lại chép nguyên:

```
Edit image 1. Keep everything in image 1 the same — the large green leafy plants behind, the reddish-brown wooden bench with its beige cushion, the white pillar and planter on the right, the round-leaf plant at the right edge, the glossy light grey tiled floor, light, camera and framing, every object at its size and place — and the child's standing pose (standing upright in the center facing the camera, feet together on the floor, both hands held together in front of the tummy) and skin tone. The child is a [little girl / little boy], [tuổi] old, [vóc dáng, chiều cao tương đối so với ghế], natural toddler proportions; body size matches the outfit size so it fits exactly right, not baggy, not tight. [Bé gái: "Keep the straight bangs and the long single braid over her shoulder as in image 1." / Bé trai: "Short boy haircut; no braid, no long bangs."] Keep the solid black privacy blot over the face as in image 1; never draw a face.

Remove the whole outfit of image 1 (sheer cream long tunic with yellow and blue floral and butterfly embroidery and blue trim, light blue wide pants, light blue padded headband, cream pouch bag with pearl handle, cream bow flats) — none of its pieces, embroidery or accessories remain. Dress the child in the outfit from image 2: [từng món: loại, màu, chi tiết, độ dài, vị trí; không ghi chất liệu]. Copy shape, colors, details and the exact fabric from image 2.
[Nếu có image 3:] Image 3 is a close-up of the print: copy it exactly, not redrawn — [mô tả ngắn hình in]; text reads exactly "[chữ]" with the same spelling and accents. Place it [vị trí], same relative size as image 2; it bends with the fabric folds, matte, not a sticker.
Ignore [móc treo, ma-nơ-canh, watermark…]. [Set có phụ kiện: "Use only the accessories shown in image 2; add no other accessories except [giày cụ thể, màu] if image 2 has no footwear." / Set không có phụ kiện: "Add [món phụ kiện cụ thể, màu]." — chỉ một trong hai.] [Có túi: "She/He holds the bag from image 2 by its handle in front of the tummy." / Không túi: "No bag; hands gently clasped in front of the tummy."] The child's feet are always covered with [giày cụ thể, màu]; never bare feet. [Áo khoác: "Worn [fully closed / open] exactly as in image 2" + áo trong nếu để mở.] [Untucked nếu áp dụng.]

The clothes hang naturally with soft real wrinkles at the elbows, waist and knees, contact shadow under the feet on the tiles. Same bright indoor phone-photo look as image 1: same sharpness, light, white balance and colors — no studio or 3D-render look, no watermark.
```

Gửi tất cả bằng **một** `generate_image_batch` (tối đa 12 ảnh/lần). Sau đó chạy `sleep 45` rồi mới `jobs_wait`; chưa xong thì `sleep 20` rồi gọi lại.

## Bước 4 — Kiểm tra bằng MỘT ảnh ghép

Tải kết quả về `/mnt/user-data/outputs/` (máy tính: `D:\ai edit video\anh-thay-do-be-lon\`, dùng `curl.exe`; phiên cloud: thư mục làm việc chính), tên `NN_mo-ta-khong-dau_yyyyMMdd-HHmm.png`. Trong **cùng lệnh** ghép một ảnh kiểm duy nhất: mỗi set một hàng gồm ảnh kết quả, vùng thân phóng to (x 15–85%, y 25–95%), ảnh mẫu crop, ảnh hình in; hàng cao 500px, tối đa 4 hàng mỗi ảnh ghép. Mở ảnh ghép **một lần**; chỉ mở thêm khi không đọc được chữ.

Trượt khi: sai loại đồ/màu/chi tiết/độ dài, vải khác mẫu, hình thêu/in bị vẽ lại, chữ sai ký tự, còn sót đồ gốc (thêu hoa bướm, viền xanh, băng đô xanh, túi ngọc trai, giày nơ kem), sai giới tính so với đồ, bé trai còn bím tóc, cỡ bé không khớp size set, thêm phụ kiện khi set đã có (trừ giày bắt buộc) hoặc thiếu phụ kiện khi set không có, bé để chân trần, áo khoác cài/mở khác ảnh mẫu, đổi dáng đứng, bối cảnh đổi, lỗi tay chân, trông như ảnh render. Mảng che mặt lộ mặt **không** tính là trượt, chỉ ghi "lộ mặt".

Ảnh trượt: gom vào một batch tạo lại, prompt cũ thêm `IMPORTANT FIX: [lần trước sai gì → phải trông thế nào]`. Tối đa 2 lần mỗi ảnh; vẫn trượt thì giữ bản tốt nhất và ghi lỗi.

## Bước 5 — Gửi kết quả

- Gửi tất cả ảnh cuối cùng trong **một** lần `SendUserFile` (`display: "attach"`) để người dùng tải thẳng trong cuộc trò chuyện. Không gọi `show_generation_by_ids`.
- Báo cáo ngắn: bảng `# | Set đồ | Mẫu bé (giới tính, tuổi) | Phụ kiện (có sẵn / tự thêm) | Kết quả`, không kể lại các bước.
