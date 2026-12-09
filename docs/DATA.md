# Mô tả dữ liệu

## Ảnh (`data/images/`, 47 tệp, khoảng 210 MB)

| Thư mục | Số tệp | Nội dung |
|---|---|---|
| `development_15/` | 15 | 15 ảnh phát triển: 9 ảnh ở vị trí D6 (`d6 (1..9).jpg`), 2 ảnh ở D9 (`IMG2026102116521x.jpg`), 2 ảnh ở D9 (`IMG_3645/3646.HEIC`), 2 ảnh ở C3 (`IMG_3924/3925.HEIC`). Cấu hình mốc nằm ở `configs/development_15/` (bản sao ở `pi5_benchmark/configs/`) |
| `d9_other/` | 7 | Các ảnh D9 khác đã thử ở các lần trước: `d9_01`, `d9_8k_fullhd`, `d9_newest`, `d9_t3`, `d9_t3_tree`, `d9_tang_3`, `d9_xa_2`. Mốc ở `data/marks_d9/` |
| `heldout_reno5_8/` | 8 | 8 ảnh kiểm (OPPO Reno5, `IMG20261207...`). Mốc và cấu hình ở `data/marks_reno5_8/` |
| `iphone11_c2/` | 16 tệp | Ảnh iPhone 11 tại C2 (`bia_da_hust_*`, `san_sau_c2_*`, `san_ta_quang_buu_*`) kèm mốc (`.json`, `_fix.json`) |

Mọi ảnh được chụp từ các tầng nhà trong một khuôn viên đại học, không có ảnh drone. Ảnh gốc có thể còn dữ liệu GPS trong EXIF.

## Mốc và vị trí tham chiếu

- `data/trees/`: danh mục tọa độ cây của D6 (`danh_muc_7_cay.json`) và D9 (`danh_muc_7_cay_d9.json`). Tọa độ và vị trí tham chiếu của camera là các ghim đọc từ ảnh vệ tinh (kết quả báo cáo dùng ghim năm 2023).
- `data/marks_d6/` (9 ảnh), `data/marks_d9/` (mốc bản cuối của `d9_8k_fullhd`, `d9_newest`, `d9_tang_3`, `d9_xa_2` và `IMG2026102116521x`), `data/marks_reno5_8/` (8 ảnh kiểm): pixel mốc đánh dấu tay, mỗi ảnh một JSON. `data/marks_d9/other/` chứa mốc của các ảnh D9 còn lại.
- `data/campus_landmark_points.kml`: các điểm mốc để xem trên ứng dụng bản đồ.
- Độ cao camera coi như đã biết (`baselines/dau_vao/dau_vao.json`, trường `H`). Tiêu cự lấy từ siêu dữ liệu thiết bị.

## Kết quả đã lưu

Không lưu bản đồ độ sâu. `baselines/dau_vao/dau_vao.json` giữ độ sâu tại các mốc của từng biến thể, đủ để chạy lại các bộ giải; `pi5_benchmark/ket_qua/` giữ số đo Raspberry Pi 5 và `phan_tich_pi.txt`.

## Không kèm theo

- Trọng số Depth Pro (`depth_pro.pt`, khoảng 1,8 GB): tải từ kho Depth Pro gốc.
- Các thư mục thí nghiệm khác (kiểm tra độ sâu DIODE, ngân sách bất định, mã chấm 8 ảnh kiểm): cung cấp khi cần.

## Lưu ý

- Một số pixel mốc và việc chọn mốc cho 15 ảnh phát triển được điều chỉnh trong quá trình phát triển, sau khi đã xem kết quả.
- `baselines/README.md` liệt kê chênh lệch giữa pixel mốc cũ và mới ở một ảnh; nên đọc trước khi so sánh số liệu.
