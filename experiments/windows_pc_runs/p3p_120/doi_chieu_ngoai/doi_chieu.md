# Đối chiếu tệp `dau_vao_P3P_R_120_bo_20261203.json` (03/12/2026)

Chạy: `py -3.9 -I -B doi_chieu.py <tệp>` (mã `phuong_phap.py` trong `goi_pnp_p3p`; Python 3.9, numpy 2.0.2, OpenCV 4.13.0, scipy 1.13.1; tệp ghi môi trường của nó là 3.12.16 / 1.26.4 / 4.11.0 / 1.14.1). Tệp không kèm kết quả dự đoán nên chưa so được số của bên gửi.

## Đầu vào
- Cùng 15 ảnh, 120 bộ 3 cây. Tọa độ GPS, tiêu cự, H, kích thước ảnh: trùng.
- Pixel trùng ở 73 bộ: kết quả P3P-R và PnP-H0 trùng của ta (lệch ≤ 5,3e-6 m).
- 47 bộ khác pixel, thuộc 7 ảnh d6:

| ảnh (tên trong tệp ngoài) | lệch |
|---|---|
| d6 (9) (121059) | 3 mốc, 7–22 px |
| d6 (8) (121101) | 4 mốc, 12–18 px |
| d6 (7) (121107) | 5 mốc, 3–26 px |
| d6 (6) (121109) | 5 mốc, 9–22 px |
| d6 (5) (121116) | 1 mốc (tree_4), 53 px |
| d6 (3) (121124) | 5 mốc, 29–77 px |
| d6 (2) (121127) | 1 mốc (tree_7), 77 px |

- Pixel của ta = `V7_Plus2_15_ANH_HAI_BO\configs`. Pixel của tệp ngoài xuất hiện ở `data\data d6 d9\backup_before_physical_id\F1.8` (18/11) và `V7_Argon\v7 plus _2\user_selected_15_20261119_105610\configs`.
- d6 (2) tree_7 có ba phiên bản: configs và 120 bộ (7760; 4330), nhãn v2 29/11 (7815; 4325), tệp ngoài (7835; 4347,5).

## Sai số ngang (m), trung bình / trung vị

| tập | P3P-R tệp ngoài | P3P-R của ta | PnP-H0 tệp ngoài | PnP-H0 của ta |
|---|---|---|---|---|
| 120 bộ | 19,77 / 9,02 (n=113) | 19,98 / 9,34 (n=112) | 6,84 / 6,03 | 7,13 / 6,14 |
| 73 bộ trùng pixel (P3P-R: 70) | 18,18 / 8,41 | 18,18 / 8,41 | 6,49 / 5,92 | 6,49 / 5,92 |
| 47 bộ khác pixel (P3P-R: 42 bộ cả hai có nghiệm) | 21,77 / 10,46 | 22,98 / 13,21 | 7,39 / 6,16 | 8,13 / 7,36 |

Trên 113 bộ P3P-R có nghiệm (tệp ngoài): PnP-H0 6,70 / 5,91; P3P-R tốt hơn PnP-H0 ở 34/113.

Chưa kiểm đợt nhãn nào đúng gốc cây hơn; không chọn nhãn theo sai số.

## W1 trên đúng 120 bộ của tệp này (`chay_w1_120.py`, `ket_qua_w1_120.json`)
Độ sâu: bản đầy đủ đọc từ bản đồ đã lưu, 24 khối nén muộn suy luận từng bộ. Trên 73 bộ trùng điểm, sai số trùng kết quả cũ (lệch 0,000 m).

| phương pháp (m) | 120 bộ TB / TV | số bộ > 20 m | 113 bộ mọi cách đều có nghiệm |
|---|---|---|---|
| W1 đầy đủ | 6,34 / 4,48 | 4 | 6,20 / 4,19 |
| W1 24 nén muộn | 6,13 / 4,06 | 5 | 5,97 / 4,03 |
| W1 độ sâu hằng | 7,83 / 4,17 | 11 | 7,73 / 4,01 |
| PnP-H0 | 6,84 / 6,03 | 0 | 6,70 / 5,91 |
| P3P-R | (113 bộ) 19,77 / 9,02 | 34 | 19,77 / 9,02 |

Hiệu TB, khoảng 95% bootstrap theo ảnh: đầy đủ − PnP-H0 −0,50 [−1,82; +0,81] (thắng 72/120); muộn − PnP-H0 −0,72 [−2,02; +0,44] (79/120); đầy đủ − hằng −1,49 [−2,24; −0,83] (65/120); muộn − hằng −1,70 [−2,71; −0,84] (77/120); đầy đủ − P3P-R −13,57 [−17,10; −10,71] (86/113).

## Các kiểu P3P trên tệp này (`cac_kieu_p3p.py`)
- Chọn nghiệm khớp ảnh nhất: TB 85,49 / TV 116,26 m (117 bộ).
- P3P-R: 19,77 / 9,02 (113 bộ).
- Nghiệm tốt nhất theo đáp án: 23,05 / 9,36 (117 bộ); trên 113 bộ P3P-R có nghiệm đúng bằng P3P-R (19,77).
- Người dùng cho biết anh ở lab chạy json của họ và báo trên 104 bộ: 70,66 / 19,28 / 4,01 ("Camera-origin"). Chưa biết 104 bộ nào; bỏ trọn ảnh không ra được 19,28. Nếu 4,01 tính trên đúng các bộ có P3P-R, nó không thể là một nghiệm P3P của dữ liệu này; cần mã.
