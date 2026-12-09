# Kiểm 4,57 m (W1 Depth Pro đầy đủ) so với 5,44 m (PnP-H0) trên 15 ảnh thật (03/12/2026)

Theo `QUY_TAC.md` (đóng băng). Mã: `chay_kiem.py` (tái dùng `buoc2\loi_mo_phong.py`, `phuong_phap.w1`, `phuong_phap.pnp_h`, `pnp_roll_mem.pnp_rs`), nhật ký `chay_kiem.log`, số đầy đủ `KET_QUA.json`. Chạy CPU, 1 tiến trình, 1 luồng, ưu tiên BelowNormal, 151 s. Bộ giải W1 sha256 `4be4e6e0fda4…` (bản vá A). Độ cao đặt tường minh: 9 d6 = 12,92 m; 165213, 165232, IMG_3645/3646/3924/3925 = 14,87 m (trùng `H_m` của bước 1, không lệch ảnh nào). Không IMU. Độ sâu = `z_bo_giai_m` của `buoc1\sau\*.json` (không chạy lại Depth Pro). Độ sâu hằng: z = 1 mọi mốc. Sai số = khoảng cách ngang (m) tới GPS camera. Không ảnh nào thất bại, không loại ảnh.

## 1. Nguồn số cũ

- 4,57 m: `tmp\doi_chung_cung_tien_nghiem\ket_qua\colab\bang_tong_hop.txt` (dòng 15) và `thu_cuc_bo\...`, bộ **S3** (Bảng 3, theo ảnh, 3 mốc), W1 đầy đủ = 4,573; dẫn lại trong `phan_bien\bo_giai_test\BAO_CAO_NGAN.md` (dòng 51, 65) và `02_ket_qua\buoc2_tong_hop.txt` (dòng 82).
- 5,44 m: cùng tệp (dòng 22), PnP-H0 trên **S3** = 5,439. Số thăm dò gốc "5,44 trên bộ theo ảnh" ở `BAO_CAO_NGAN.md` dòng 72; Test 2 của cùng bảng cho PnP-H0 trên **S4A** (Pi 26/11 theo ảnh) = 5,514. Tức 4,57 và 5,44 cùng ở bộ S3.
- Đầu vào cũ: `doi_chung_cung_tien_nghiem\dau_vao\dau_vao.json` (nạp theo `bo_giai_test\04_chay_tat_ca\chay_tat_ca.py`). Độ cao cũ (bản H2) = 14,87 m cho 6 ảnh 165213/165232/iPhone và 12,92 m cho 9 ảnh d6 (tên cũ IMG2026102312xxxx) → **giống hệt quy tắc mới**. Cùng bộ giải (sha trùng). Nhãn: 3 mốc, cùng id với bộ A mới.
- Tái lập bằng mã này trên đầu vào cũ: W1 đầy đủ 4,5726 (cũ 4,5726), PnP-H0 5,4393 (cũ 5,4393), S4A 5,5140, S4B 5,1362 → khớp tới 1e-8 m.

## 2. Số mới (m, n = 15 mỗi bộ)

| Phương pháp | A: TB | A: TV | A: max | A ≤5 m | B: TB | B: TV | B: max | B ≤5 m |
|---|---|---|---|---|---|---|---|---|
| W1 Depth Pro đầy đủ | 4,82 | 2,34 | 17,91 | 10 | 2,79 | 2,70 | 7,12 | 13 |
| W1 24 khối nén muộn | 4,60 | 2,37 | 19,80 | 10 | 2,64 | 2,37 | 6,82 | 13 |
| W1 6 khối nén sớm (đề xuất) | 9,59 | 3,50 | 24,72 | 9 | 2,38 | 2,38 | 3,96 | 15 |
| W1 độ sâu hằng | 8,32 | 3,37 | 26,11 | 10 | 2,36 | 2,51 | 4,01 | 15 |
| PnP-H0 (roll = 0) | 5,51 | 4,67 | 15,63 | 9 | 5,14 | 4,97 | 8,73 | 8 |
| PnP-Hr (roll tự do) | 16,75 | 6,55 | 64,77 | 7 | 3,20 | 3,08 | 6,57 | 13 |
| PnP-Rq (σ_px = 0,008f, σ_roll = 5°) | 6,73 | 2,35 | 25,80 | 9 | 3,08 | 3,17 | 5,33 | 13 |

TB theo cụm (D6 n=9 / D9-a n=2 / iPhone n=4). A: W1 đầy đủ 5,18 / 9,56 / 1,64; PnP-H0 6,67 / 6,14 / 2,60. B: W1 đầy đủ 3,03 / 4,03 / 1,64; PnP-H0 5,55 / 8,35 / 2,60.

## 3. Hiệu cặp theo ảnh (âm = vế trái tốt hơn), bootstrap 10 000 lần, seed 20261203

| Bộ | Hiệu | TB | TV | KTC 95% theo ảnh | KTC 95% theo cụm (3 cụm) | Thắng/thua |
|---|---|---|---|---|---|---|
| A | W1 đầy đủ − PnP-H0 | −0,69 | −0,73 | [−2,09; +0,62] | [−1,49; +3,42] | 11/4 |
| A | W1 nén muộn − PnP-H0 | −0,91 | −0,93 | [−2,42; +0,64] | [−0,98; −0,65] | 12/3 |
| A | W1 nén sớm − PnP-H0 | +4,07 | +1,89 | [+1,34; +7,16] | [+0,32; +14,33] | 5/10 |
| A | W1 hằng − PnP-H0 | +2,81 | +0,75 | [−0,31; +6,17] | [+0,32; +12,48] | 6/9 |
| A | **W1 đầy đủ − W1 hằng** | −3,50 | −2,54 | [−7,21; −0,35] | [−9,06; −1,28] | 11/4 |
| B | W1 đầy đủ − PnP-H0 | −2,34 | −2,20 | [−3,55; −1,14] | [−4,32; −0,96] | 14/1 |
| B | W1 nén muộn − PnP-H0 | −2,50 | −1,68 | [−4,02; −0,99] | [−4,45; −0,88] | 13/2 |
| B | W1 nén sớm − PnP-H0 | −2,75 | −2,55 | [−4,17; −1,35] | [−4,56; +0,32] | 13/2 |
| B | W1 hằng − PnP-H0 | −2,77 | −2,42 | [−4,15; −1,38] | [−4,36; +0,32] | 13/2 |
| B | **W1 đầy đủ − W1 hằng** | +0,43 | +0,34 | [−0,54; +1,42] | [−1,28; +1,27] | 4/11 |

Thêm (A / B): W1 đầy đủ − PnP-Rq −1,91 [−5,08; +1,33] / −0,29 [−1,49; +0,74]; W1 đầy đủ − PnP-Hr −11,93 [−22,31; −3,80] / −0,41 [−1,82; +0,82].

KTC theo cụm: chỉ 3 cụm (D6, D9-a, iPhone) nên bootstrap cụm chỉ có 10 tổ hợp khác nhau; khoảng gần như là [min; max] của TB các cụm, không phải ước lượng tin cậy được. Chỉ dùng để thấy chiều của từng cụm.

## 4. Chênh lệch so với số cũ và lý do

Bộ A mới = S3 cũ trừ đúng một điểm: mốc tree_7 của d6 (2) (= IMG20261023121127) đổi pixel (7815, 4325) → (7760, 4330), lệch 55 px; giá trị mới trùng S4A cũ. GT, ENU mốc, độ cao, id mốc, bộ giải: không đổi (lệch 0).
- W1 đầy đủ 4,57 → 4,82 (+0,25): (i) độ sâu Depth Pro của bước 1 khác lần chạy cũ ~1% (ví dụ 165213: 5,85/7,10/7,45 → 5,83/7,07/7,44): đầu vào cũ + độ sâu mới = 4,67 (+0,10; lớn nhất 165213 9,60 → 10,31, d6 (7) 1,78 → 2,34); (ii) pixel d6 (2): 15,66 → 17,91 (+0,15 trên TB).
- PnP-H0 5,44 → 5,51 (+0,07): chỉ do pixel d6 (2) (14,51 → 15,63); trùng số S4A cũ 5,514. PnP-H0 không dùng độ sâu.
- Không phải do độ cao mới, bản vá A hay nhãn v2: ba thứ này giống hệt lần chạy cũ (nhãn v2 chỉ thuộc S2 4-5 mốc, không dùng ở đây).

## 5. Kết luận (chỉ theo quy tắc mục 5)

- Bộ A: W1 đầy đủ − PnP-H0 = −0,69 m, KTC 95% theo ảnh [−2,09; +0,62] chứa 0 → **không có khác biệt có ý nghĩa**. Số "4,57 < 5,44" tái lập được về mã, nhưng khoảng cách 0,7-0,9 m nằm trong nhiễu giữa ảnh.
- Bộ B: −2,34 m, KTC theo ảnh [−3,55; −1,14], 14/15 ảnh → có khác biệt ở mức theo ảnh; nhưng B chọn theo đáp án (cận trên) và mọi biến thể W1 kể cả độ sâu hằng cũng có hiệu tương tự (−2,5 đến −2,8), nên khác biệt này không đến từ Depth Pro.
- Depth Pro có ích không: bộ A có (đầy đủ − hằng −3,50, KTC [−7,21; −0,35]); bộ B không (+0,43, KTC [−0,54; +1,42]).

## 6. Điểm bất thường

- d6 (8), bộ A: W1 đầy đủ 11,78 m nhưng W1 độ sâu hằng 2,68 m (độ sâu làm hỏng). 165213 bộ A: W1 đầy đủ 10,31 nhưng nén muộn 0,79.
- Hai ảnh D9-a bộ A kéo TB W1 đầy đủ (9,56 so với PnP-H0 6,14); bỏ qua cụm này W1 đầy đủ tốt hơn ở D6 và iPhone. Không loại ảnh nào.
- PnP-Hr bộ A, cụm D9-a: 63,7 và 64,8 m (roll ước lượng ~11°, theo bảng cũ cùng đầu vào); PnP-Rq cùng ảnh 1,11 và 0,46 m.
- Bộ B: W1 nén sớm/hằng (2,36-2,38) ≤ W1 đầy đủ (2,79): độ sâu không giúp trên bộ mốc chọn theo đáp án.
- 5 ảnh có A = B (IMG_3645/3646/3924/3925, d6 (3)) xuất hiện trong cả hai bảng; với các ảnh này bước 1 chỉ lưu độ sâu nén ở bộ A (`giong_A`), mã dùng lại số đó.
- Cả hai bộ giải chịu lỗi tọa độ GPS cây (điểm tán); D6 là một cụm vị trí (9/15 ảnh).
