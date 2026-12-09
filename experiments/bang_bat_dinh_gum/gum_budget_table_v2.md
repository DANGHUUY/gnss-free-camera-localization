# Ngân sách bất định GUM Supplement 1 — Bản v2 (tọa độ 2023 và độ lặp ghim đo thực tế)

Mỗi ước lượng dùng M=2000 mẫu. Mỗi `u` là độ không đảm bảo chuẩn theo RMS ngang `sqrt(var(E) + var(N))`, tính quanh trung bình Monte Carlo. Bias E/N so với nghiệm danh định được ghi riêng trong `gum_per_image_v2.csv`.
Chế độ nhiễu landmark: `2d_rms` (xem ghi chú). Tỷ phần phương sai OAT = `u_j² / Σu_k²` cho từng ảnh (không tính cột độ nhạy `u_map`).

## W1_p24_late, A_MEASURED_0.15m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.0821 | 0.1500 | 0.3657 |
| u_tilt (roll) | [ASSUMED] roll 2° | 1.3341 | 0.7421 | 6.3734 |
| u_pixel | [ASSUMED] 8 px | 1.4354 | 0.9128 | 2.5292 |
| u_focal | [ASSUMED] 25 px | 0.3051 | 0.2685 | 0.5966 |
| u_landmark | [MEASURED u_pin từng cây; D6_6/D6_7 + ASSUMED 0,8 m năm] | 3.0779 | 1.4086 | 5.6633 |
| u_landmark (+u_map 1,5 m) | [MIXED: độ nhạy thêm ASSUMED u_map=1,5 m] | 9.6120 | 1.8904 | 14.6621 |
| u_comp | [MEASURED] từng mốc | 1.9752 | 3.5783 | 7.6956 |
| u_c | [MIXED: MEASURED + ASSUMED] | 4.0274 | 2.1043 | 9.1599 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 8.0548 | 4.2086 | 18.3198 |
| u_cam_ref | [MEASURED] độ lặp camera tham chiếu | 0.5869 | 0.0839 | 1.1838 |
| u_total_eval | [MIXED + MEASURED u_cam_ref] | 4.0700 | 2.0754 | 9.1787 |

Theo 3 cụm D6, D9, C3 (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_lm (+u_map 1,5m) | u_comp | u_c | U (k=2) | u_cam_ref | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0.174 / 0.302 / 0.366 | 1.579 / 0.363 / 6.373 | 1.435 / 0.926 / 2.529 | 0.452 / 0.294 / 0.597 | 3.841 / 1.389 / 5.663 | 9.875 / 0.772 / 14.662 | 2.562 / 2.189 / 5.926 | 4.781 / 1.780 / 9.160 | 9.561 / 3.560 / 18.320 | 0.587 / 0.000 / 0.587 | 4.816 / 1.767 / 9.179 |
| D9 | 4 | 0.021 / 0.013 / 0.043 | 0.960 / 0.365 / 1.652 | 1.525 / 0.155 / 1.551 | 0.408 / 0.230 / 0.519 | 3.007 / 0.487 / 4.688 | 9.489 / 2.317 / 13.279 | 2.268 / 4.865 / 7.696 | 4.404 / 2.704 / 8.697 | 8.808 / 5.409 / 17.394 | 0.671 / 0.000 / 0.671 | 4.457 / 2.678 / 8.723 |
| C3 | 2 | 0.083 / 0.000 / 0.083 | 0.919 / 0.010 / 0.929 | 0.208 / 0.003 / 0.211 | 0.207 / 0.007 / 0.214 | 0.847 / 0.001 / 0.848 | 3.721 / 0.108 / 3.828 | 0.465 / 0.097 / 0.562 | 1.393 / 0.024 / 1.417 | 2.786 / 0.048 / 2.835 | 1.184 / 0.000 / 1.184 | 1.828 / 0.018 / 1.847 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 0.1 / 0.3 / 0.9 | 10.6 / 10.0 / 48.7 | 4.1 / 3.6 / 11.6 | 0.5 / 0.3 / 1.5 | 58.2 / 34.0 / 92.6 | 20.7 / 21.5 / 48.8 |
| D9 | 0.0 / 0.0 / 0.0 | 4.7 / 1.7 / 5.9 | 11.0 / 15.8 / 19.3 | 1.2 / 1.9 / 2.2 | 49.9 / 45.3 / 73.6 | 32.7 / 65.1 / 68.6 |
| C3 | 0.4 / 0.0 / 0.4 | 45.0 / 1.6 / 46.6 | 2.3 / 0.1 / 2.4 | 2.3 / 0.3 / 2.6 | 38.3 / 2.1 / 40.4 | 11.8 / 4.1 / 15.9 |

## W1_p24_late, B_ASSUMED_1.0m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.5180 | 1.0154 | 2.4548 |
| u_tilt (roll) | [ASSUMED] roll 2° | 1.3617 | 0.7834 | 6.4050 |
| u_pixel | [ASSUMED] 8 px | 1.4668 | 0.9172 | 2.5736 |
| u_focal | [ASSUMED] 25 px | 0.3077 | 0.2699 | 0.6337 |
| u_landmark | [MEASURED u_pin từng cây; D6_6/D6_7 + ASSUMED 0,8 m năm] | 3.0879 | 1.4313 | 5.5794 |
| u_landmark (+u_map 1,5 m) | [MIXED: độ nhạy thêm ASSUMED u_map=1,5 m] | 9.5640 | 1.9160 | 14.6787 |
| u_comp | [MEASURED] từng mốc | 2.0081 | 3.5746 | 7.8474 |
| u_c | [MIXED: MEASURED + ASSUMED] | 4.2774 | 2.1825 | 9.6279 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 8.5547 | 4.3649 | 19.2557 |
| u_cam_ref | [MEASURED] độ lặp camera tham chiếu | 0.5869 | 0.0839 | 1.1838 |
| u_total_eval | [MIXED + MEASURED u_cam_ref] | 4.3175 | 2.1496 | 9.6457 |

Theo 3 cụm D6, D9, C3 (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_lm (+u_map 1,5m) | u_comp | u_c | U (k=2) | u_cam_ref | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 1.155 / 1.958 / 2.455 | 1.581 / 0.369 / 6.405 | 1.467 / 0.955 / 2.574 | 0.464 / 0.272 / 0.634 | 3.839 / 1.261 / 5.579 | 9.593 / 1.102 / 14.679 | 2.645 / 2.266 / 6.059 | 5.142 / 1.702 / 9.628 | 10.283 / 3.403 / 19.256 | 0.587 / 0.000 / 0.587 | 5.175 / 1.690 / 9.646 |
| D9 | 4 | 0.146 / 0.094 / 0.312 | 0.987 / 0.487 / 1.937 | 1.518 / 0.162 / 1.555 | 0.406 / 0.243 / 0.525 | 2.991 / 0.437 / 4.596 | 10.168 / 3.321 / 12.588 | 2.308 / 4.960 / 7.847 | 4.398 / 2.551 / 8.735 | 8.796 / 5.102 / 17.470 | 0.671 / 0.000 / 0.671 | 4.451 / 2.527 / 8.761 |
| C3 | 2 | 0.564 / 0.001 / 0.566 | 0.922 / 0.000 / 0.922 | 0.208 / 0.003 / 0.211 | 0.209 / 0.009 / 0.218 | 0.850 / 0.014 / 0.864 | 3.750 / 0.096 / 3.846 | 0.458 / 0.093 / 0.550 | 1.500 / 0.006 / 1.506 | 3.000 / 0.012 / 3.013 | 1.184 / 0.000 / 1.184 | 1.911 / 0.005 / 1.916 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 2.9 / 12.8 / 29.7 | 11.5 / 7.7 / 50.1 | 4.1 / 4.2 / 10.1 | 0.5 / 0.1 / 1.3 | 40.3 / 33.1 / 92.3 | 20.2 / 19.3 / 47.2 |
| D9 | 0.1 / 0.0 / 0.1 | 5.0 / 1.4 / 5.7 | 10.9 / 16.2 / 19.3 | 1.2 / 2.0 / 2.3 | 50.6 / 44.5 / 72.9 | 32.0 / 64.3 / 69.3 |
| C3 | 14.5 / 0.4 / 15.0 | 38.7 / 1.0 / 39.7 | 2.0 / 0.0 / 2.0 | 2.0 / 0.2 / 2.2 | 33.0 / 1.9 / 34.9 | 9.8 / 3.6 / 13.4 |

## PnP-H0, A_MEASURED_0.15m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.2159 | 0.2084 | 0.3278 |
| u_tilt (roll) | [ASSUMED] roll 2° | 6.6908 | 6.0786 | 13.3407 |
| u_pixel | [ASSUMED] 8 px | 1.1119 | 0.8160 | 2.2985 |
| u_focal | [ASSUMED] 25 px | 0.2758 | 0.2124 | 0.5721 |
| u_landmark | [MEASURED u_pin từng cây; D6_6/D6_7 + ASSUMED 0,8 m năm] | 1.8336 | 0.2786 | 2.1206 |
| u_landmark (+u_map 1,5 m) | [MIXED: độ nhạy thêm ASSUMED u_map=1,5 m] | 4.9833 | 1.5218 | 6.4393 |
| u_c | [MIXED: MEASURED + ASSUMED] | 6.9346 | 5.5228 | 13.7021 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 13.8693 | 11.0456 | 27.4041 |
| u_cam_ref | [MEASURED] độ lặp camera tham chiếu | 0.5869 | 0.0839 | 1.1838 |
| u_total_eval | [MIXED + MEASURED u_cam_ref] | 6.9670 | 5.5059 | 13.7146 |

Theo 3 cụm D6, D9, C3 (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_lm (+u_map 1,5m) | u_comp | u_c | U (k=2) | u_cam_ref | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0.221 / 0.090 / 0.328 | 7.722 / 4.934 / 13.341 | 0.584 / 0.758 / 2.298 | 0.266 / 0.133 / 0.572 | 1.865 / 0.226 / 2.121 | 5.445 / 0.984 / 5.675 | — | 7.734 / 3.994 / 13.702 | 15.467 / 7.988 / 27.404 | 0.587 / 0.000 / 0.587 | 7.756 / 3.978 / 13.715 |
| D9 | 4 | 0.141 / 0.243 / 0.298 | 9.022 / 4.794 / 11.720 | 1.267 / 0.164 / 1.388 | 0.405 / 0.242 / 0.531 | 1.803 / 0.058 / 1.853 | 5.623 / 1.349 / 6.439 | — | 9.317 / 4.941 / 11.912 | 18.633 / 9.882 / 23.823 | 0.671 / 0.000 / 0.671 | 9.342 / 4.927 / 11.931 |
| C3 | 2 | 0.084 / 0.001 / 0.085 | 1.658 / 0.003 / 1.661 | 0.278 / 0.006 / 0.283 | 0.222 / 0.002 / 0.224 | 0.771 / 0.012 / 0.782 | 3.410 / 0.011 / 3.421 | — | 1.828 / 0.020 / 1.847 | 3.655 / 0.040 / 3.695 | 1.184 / 0.000 / 1.184 | 2.177 / 0.017 / 2.194 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 0.1 / 0.3 / 0.5 | 94.2 / 17.2 / 98.4 | 1.6 / 2.7 / 6.2 | 0.1 / 0.1 / 0.5 | 5.3 / 16.9 / 19.3 | — |
| D9 | 0.0 / 0.0 / 0.1 | 93.3 / 5.7 / 96.1 | 2.0 / 1.5 / 3.0 | 0.3 / 0.5 / 0.6 | 4.3 / 3.8 / 6.7 | — |
| C3 | 0.2 / 0.0 / 0.2 | 79.1 / 0.6 / 79.6 | 2.2 / 0.1 / 2.3 | 1.4 / 0.0 / 1.4 | 17.1 / 0.4 / 17.5 | — |

## PnP-H0, B_ASSUMED_1.0m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 1.4858 | 1.4240 | 2.1284 |
| u_tilt (roll) | [ASSUMED] roll 2° | 6.5235 | 6.0662 | 13.0956 |
| u_pixel | [ASSUMED] 8 px | 1.1194 | 0.8311 | 2.3825 |
| u_focal | [ASSUMED] 25 px | 0.2823 | 0.2077 | 0.5632 |
| u_landmark | [MEASURED u_pin từng cây; D6_6/D6_7 + ASSUMED 0,8 m năm] | 1.8310 | 0.2592 | 2.1109 |
| u_landmark (+u_map 1,5 m) | [MIXED: độ nhạy thêm ASSUMED u_map=1,5 m] | 4.8884 | 1.6145 | 6.6135 |
| u_c | [MIXED: MEASURED + ASSUMED] | 6.8039 | 5.4494 | 13.2856 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 13.6078 | 10.8987 | 26.5711 |
| u_cam_ref | [MEASURED] độ lặp camera tham chiếu | 0.5869 | 0.0839 | 1.1838 |
| u_total_eval | [MIXED + MEASURED u_cam_ref] | 6.8369 | 5.4347 | 13.2985 |

Theo 3 cụm D6, D9, C3 (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_lm (+u_map 1,5m) | u_comp | u_c | U (k=2) | u_cam_ref | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 1.554 / 0.616 / 2.128 | 7.595 / 4.676 / 13.096 | 0.593 / 0.772 / 2.382 | 0.258 / 0.134 / 0.563 | 1.877 / 0.278 / 2.111 | 5.355 / 1.007 / 5.738 | — | 7.667 / 4.045 / 13.286 | 15.334 / 8.090 / 26.571 | 0.587 / 0.000 / 0.587 | 7.690 / 4.030 / 13.299 |
| D9 | 4 | 0.974 / 1.660 / 1.981 | 9.038 / 5.193 / 12.042 | 1.268 / 0.191 / 1.393 | 0.394 / 0.224 / 0.519 | 1.820 / 0.042 / 1.868 | 5.609 / 1.531 / 6.614 | — | 9.398 / 5.320 / 12.220 | 18.796 / 10.640 / 24.441 | 0.671 / 0.000 / 0.671 | 9.424 / 5.305 / 12.239 |
| C3 | 2 | 0.576 / 0.005 / 0.581 | 1.619 / 0.004 / 1.623 | 0.271 / 0.006 / 0.278 | 0.216 / 0.007 / 0.222 | 0.767 / 0.008 / 0.775 | 3.428 / 0.011 / 3.439 | — | 1.889 / 0.052 / 1.941 | 3.778 / 0.104 / 3.882 | 1.184 / 0.000 / 1.184 | 2.229 / 0.044 / 2.273 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 3.5 / 13.1 / 17.1 | 93.5 / 27.4 / 96.0 | 1.4 / 3.0 / 5.5 | 0.1 / 0.1 / 0.4 | 5.6 / 14.0 / 16.8 | — |
| D9 | 1.1 / 2.2 / 2.8 | 91.6 / 4.2 / 94.4 | 2.1 / 1.6 / 2.9 | 0.3 / 0.5 / 0.6 | 4.6 / 4.6 / 6.9 | — |
| C3 | 9.1 / 0.1 / 9.1 | 71.6 / 0.4 / 72.0 | 2.0 / 0.1 / 2.1 | 1.3 / 0.1 / 1.3 | 16.1 / 0.2 / 16.3 | — |

## Ghi chú tham số và giới hạn

- `u_H`: Case A σ = 0,15 m [MEASURED]; Case B σ = 1,0 m [ASSUMED].
- `u_tilt`: chỉ lấy mẫu ROLL với σ = 2,0° [ASSUMED] bằng phép xoay 2D quanh tâm ảnh (không cộng pitch giả lập như bản v1).
- `u_pixel`: σ = 8,0 px [ASSUMED] độc lập từng mốc và từng trục; `u_focal`: σ = 25,0 px [ASSUMED].
- `u_landmark`: dùng độ lặp ghim `u_pin` [MEASURED] theo từng cây vật lý (không gộp sai số tuyệt đối bản đồ vào mặc định); riêng D6 cây 6 và 7 tổ hợp căn bậc hai tổng bình phương với 0,8 m [ASSUMED] do hiệu chỉnh năm 2021→2023. `u_map = 1,5 m` [ASSUMED] chỉ xuất ở cột độ nhạy riêng.
- `u_comp`: [MEASURED] theo từng mốc từ tỷ lệ `z/sum(z)` giữa `p24_late` và `day_du` (lognormal độc lập giữ kỳ vọng bằng 1; chỉ áp dụng cho W1).
- `u_cam_ref` [MEASURED] (độ lặp tọa độ camera tham chiếu, tách riêng khỏi `u_c`): D6 σE=0.14, σN=0.57 m; D9 σE=0.30, σN=0.60 m; C3 σE=0.97, σN=0.68 m. `u_total_eval = sqrt(u_c² + u_cam_ref²)`.
- Giới hạn: chưa mô hình hóa nhiễu nội tại của Depth Pro, sai số tuyệt đối của ảnh vệ tinh so với trắc địa thực địa (chỉ đo độ lặp ghim), và độ nghiêng công trình trên ảnh vệ tinh.

## Kiểm tra ảnh IMG20261023121101: u_comp theo từng mốc [MEASURED] và đồng đều 4,1% [ASSUMED]

| Nhiễu | Nhãn | u_comp (m) | Bias E (m) | Bias N (m) | σ tương đối từng mốc |
|---|---|---:|---:|---:|---|
| marker_measured | [MEASURED] | 4.3505 | 0.1239 | -0.3231 | `[0.055500806616822995, 0.02932153631200063, 0.015998552418971856]` |
| uniform_4.1pct_ASSUMED | [ASSUMED] | 4.0294 | -0.0819 | -0.7072 | `[0.041, 0.041, 0.041]` |
