# GUM Monte Carlo v2 — Hướng dẫn ngắn

Script `run_gum_monte_carlo_v2.py` tái lập ngân sách bất định GUM Supplement 1 cho 15 ảnh bộ S3 (W1 `p24_late` và PnP-H0) dùng tọa độ ghim lặp năm 2023 và độ lặp ghim `u_pin` đo thực tế theo từng cây vật lý.

## Lệnh chạy

```powershell
py -3.9 -B run_gum_monte_carlo_v2.py --M 2000 --workers 7 --seed 42
```

Kiểm thu danh định 2023 trước khi chạy Monte Carlo:

```powershell
py -3.9 -B run_gum_monte_carlo_v2.py --check-only
```

Lần chạy gần nhất: M=2000, workers=7, seed=42, chế độ landmark=`2d_rms`, thời gian phần Monte Carlo song song 0.67 giờ (40.4 phút).

## Điểm khác biệt chính so với bản v1

- Tọa độ danh định mốc và camera cập nhật theo ảnh vệ tinh 2023 (`ghim_lap_D6.json`, `ghim_lap_D9.json`, `ghim_lap_C3_2023.json`), gồm hiệu chỉnh vector +0,19 m Đông, +1,88 m Bắc cho D6 cây 6 và 7.
- Kiểm thu danh định 15 ảnh tự động đối chiếu `bang3_toa_do_2023.txt` (ngưỡng lệch ≤ 0,05 m) trước khi chạy Monte Carlo.
- `u_landmark` dùng độ lặp ghim `u_pin` [MEASURED] riêng từng cây (D6 cây 6, 7 tổ hợp thêm 0,8 m [ASSUMED] do hiệu chỉnh năm); `u_map = 1,5 m` [ASSUMED] chỉ xuất ở cột độ nhạy riêng, không đưa vào mặc định.
- `u_tilt` chỉ lấy mẫu ROLL (σ = 2,0° [ASSUMED]), loại bỏ thành phần pitch trùng phép quay 2D ở bản v1.
- `u_cam_ref` [MEASURED] đủ cả 3 cụm D6, D9, C3 (tách riêng khỏi `u_c`; `u_total_eval = sqrt(u_c² + u_cam_ref²)`).

## Tệp đầu ra

- `gum_per_image_v2.csv`: kết quả từng ảnh/phương pháp/case H, độ nhạy `u_map = 1,5 m`, bias E/N và tỷ phần phương sai OAT.
- `gum_budget_table_v2.md`: bảng tổng hợp trung vị, IQR, max trên 15 ảnh và theo 3 cụm D6, D9, C3.
- `so_sanh_v1_v2.md`: đối chiếu `u_c` và `% phương sai u_landmark` giữa v1 và v2; so `u_c` và `u_total_eval` với sai số quan sát.
- `gum_quet_H_nghieng_v2.md`: quét tất định lệch H và góc ROLL.
- `gum_pnp_warm_validation_v2.csv`: đối chiếu warm-start PnP-H0 với lưới 120 điểm khởi tạo.

## Giới hạn

Các số liệu ghim lặp phản ánh độ lặp khi chấm điểm trên ảnh vệ tinh, không phải sai số tuyệt đối so với tọa độ trắc địa mặt đất. Chưa mô hình hóa nhiễu nội tại của Depth Pro và độ nghiêng công trình trên ảnh vệ tinh.
