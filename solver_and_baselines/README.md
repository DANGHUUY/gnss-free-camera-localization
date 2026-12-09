# Gói PnP-H0 / P3P-R / W1 và đầu vào JSON (đóng gói 03/12/2026)

## Chạy
    py -3.9 -B tai_lap.py S3
(đổi S3 thành S2, S4A, S4B để xem bộ khác; tôi chỉ chạy thử S3.) Cần numpy, opencv-python, scipy, Pillow.

## Kết quả chạy thử từ chính gói này, bộ S3 (Bảng 3, bộ mốc theo ảnh, 3 mốc, 15 ảnh), sai số ngang, m
| phương pháp | trung bình | trung vị |
|---|---:|---:|
| W1 Depth Pro đầy đủ | 4,5726 | 1,9520 |
| W1 24 khối nén muộn | 4,8956 | 2,3796 |
| W1 6 khối nén sớm | 9,5232 | 3,4933 |
| W1 độ sâu hằng | 8,2141 | 3,3717 |
| W1 độ sâu lý tưởng (chỉ chẩn đoán) | 4,7800 | 2,6317 |
| PnP-H0 | 5,4393 | 4,6695 |
| P3P-R | 22,0027 | 9,3183 |

Khớp: Depth Pro đầy đủ 4,573, hằng 8,214, PnP-H0 5,44.
Lệch nhỏ cần biết: 6 khối ở đây 9,523 (Bảng 3 trong process.md ghi 9,493); 24 khối nén muộn 4,896 (bo_giai_test ghi 4,85). Chưa truy nguyên.

## Cảnh báo khi dùng số
- S3 dùng pixel mốc cũ của d6 (2) (IMG20261023121127, tree_7). Cấu hình hiện tại đổi pixel đó; chạy lại ra W1 đầy đủ 4,82, PnP-H0 5,51 (xem tham_chieu/KET_QUA_kiem_457_544.md).
- W1 đầy đủ − PnP-H0 ở bộ theo ảnh (số mới): −0,69 m, KTC 95% [−2,09; +0,62], chứa 0. Không viết "tốt hơn PnP", "vượt P3P".
- P3P-R: quy tắc chọn nghiệm ở QUY_TAC_DONG_BANG.md (trước camera, camera thẳng, độ cao gần H nhất).
- Độ cao: H trong dau_vao.json (6 ảnh 14,87 m; 9 ảnh d6 12,92 m theo bảng chốt); trường height_fixed_m trong ref là giá trị cũ.

## Tệp
- ma/phuong_phap.py: w1, p3p_r, pnp_h (pnp_h(d, False) = PnP-H0)
- W1_solver/app/google_colab_v3.py + THAY_DOI.md: bộ giải W1 đã vá A
- dau_vao/dau_vao.json: các bộ S2, S3, S4A, S4B (mốc pixel + GPS, tiêu cự, H, GT, độ sâu từng biến thể). Chứa tọa độ GPS thật.
- tai_lap.py: viết mới cho gói này
- tham_chieu/: quy tắc đóng băng, bảng số cũ, kết quả kiểm 4,57/5,44
- PnP-Hr dùng pnp_h(d, True). PnP-Rq không nằm trong gói.
