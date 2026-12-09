# Ngân sách bất định GUM Supplement 1 — Bản v2 (tọa độ 2023 và độ lặp ghim đo thực tế)

Mỗi ước lượng dùng M=2000 mẫu. Mỗi `u` là độ không đảm bảo chuẩn theo RMS ngang `sqrt(var(E) + var(N))`, tính quanh trung bình Monte Carlo. Bias E/N so với nghiệm danh định được ghi riêng trong `gum_per_image_v2.csv`.
Chế độ nhiễu landmark: `2d_rms` (xem ghi chú). Tỷ phần phương sai OAT = `u_j² / Σu_k²` cho từng ảnh (không tính cột độ nhạy `u_map`).

## W1_p24_late, A_MEASURED_0.15m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.0829 | 0.2304 | 0.4162 |
| u_tilt (roll) | [ASSUMED] roll 2° | 1.2016 | 0.7796 | 6.4269 |
| u_pixel | [ASSUMED] 8 px | 1.4746 | 0.9434 | 2.1096 |
| u_focal | [ASSUMED] 25 px | 0.3148 | 0.2747 | 0.8442 |
| u_landmark | [MEASURED u_pin từng cây; D6_6/D6_7 + ASSUMED 0,8 m năm] | 3.3610 | 1.4582 | 4.6809 |
| u_landmark (+u_map 1,5 m) | [MIXED: độ nhạy thêm ASSUMED u_map=1,5 m] | 9.7121 | 1.7902 | 14.4186 |
| u_comp | [MEASURED] từng mốc | 2.0356 | 3.3580 | 7.0744 |
| u_c | [MIXED: MEASURED + ASSUMED] | 4.0613 | 1.6507 | 9.0951 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 8.1225 | 3.3013 | 18.1902 |
| u_cam_ref | [MEASURED] độ lặp camera tham chiếu | 0.5869 | 0.0839 | 1.1838 |
| u_total_eval | [MIXED + MEASURED u_cam_ref] | 4.1035 | 1.6263 | 9.1140 |

Theo 3 cụm D6, D9, C3 (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_lm (+u_map 1,5m) | u_comp | u_c | U (k=2) | u_cam_ref | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0.179 / 0.316 / 0.416 | 1.687 / 0.700 / 6.427 | 1.475 / 0.997 / 2.110 | 0.376 / 0.292 / 0.844 | 3.924 / 1.096 / 4.566 | 9.754 / 0.523 / 14.419 | 2.065 / 1.901 / 6.997 | 4.974 / 0.970 / 9.095 | 9.947 / 1.940 / 18.190 | 0.587 / 0.000 / 0.587 | 5.008 / 0.962 / 9.114 |
| D9 | 4 | 0.021 / 0.008 / 0.026 | 0.880 / 0.185 / 1.098 | 1.531 / 0.181 / 1.573 | 0.402 / 0.227 / 0.519 | 2.999 / 0.493 / 4.681 | 9.431 / 2.534 / 14.315 | 1.253 / 3.159 / 7.074 | 3.714 / 1.662 / 8.560 | 7.428 / 3.325 / 17.121 | 0.671 / 0.000 / 0.671 | 3.774 / 1.646 / 8.587 |
| C3 | 2 | 0.083 / 0.000 / 0.083 | 0.917 / 0.010 / 0.927 | 0.210 / 0.005 / 0.215 | 0.210 / 0.006 / 0.216 | 0.845 / 0.004 / 0.849 | 3.735 / 0.106 / 3.841 | 0.433 / 0.059 / 0.492 | 1.383 / 0.001 / 1.384 | 2.765 / 0.002 / 2.768 | 1.184 / 0.000 / 1.184 | 1.820 / 0.001 / 1.821 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 0.2 / 0.4 / 0.6 | 10.2 / 4.4 / 50.3 | 4.6 / 1.2 / 10.1 | 0.5 / 0.3 / 2.5 | 50.3 / 20.0 / 92.5 | 21.7 / 24.0 / 58.8 |
| D9 | 0.0 / 0.0 / 0.0 | 5.1 / 1.4 / 6.3 | 12.5 / 13.5 / 19.3 | 1.4 / 1.7 / 2.2 | 62.7 / 25.8 / 73.9 | 17.3 / 41.4 / 66.1 |
| C3 | 0.4 / 0.0 / 0.4 | 45.7 / 0.4 / 46.1 | 2.4 / 0.2 / 2.6 | 2.4 / 0.2 / 2.6 | 38.9 / 1.6 / 40.5 | 10.3 / 2.5 / 12.8 |

## W1_p24_late, B_ASSUMED_1.0m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.5280 | 1.5303 | 2.7023 |
| u_tilt (roll) | [ASSUMED] roll 2° | 1.3800 | 0.7989 | 6.4521 |
| u_pixel | [ASSUMED] 8 px | 1.4855 | 0.9381 | 2.1295 |
| u_focal | [ASSUMED] 25 px | 0.3019 | 0.2642 | 0.8604 |
| u_landmark | [MEASURED u_pin từng cây; D6_6/D6_7 + ASSUMED 0,8 m năm] | 3.1891 | 1.3338 | 4.5380 |
| u_landmark (+u_map 1,5 m) | [MIXED: độ nhạy thêm ASSUMED u_map=1,5 m] | 9.4688 | 1.9863 | 14.4343 |
| u_comp | [MEASURED] từng mốc | 2.1136 | 3.3129 | 7.0280 |
| u_c | [MIXED: MEASURED + ASSUMED] | 4.2864 | 1.9339 | 9.2765 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 8.5729 | 3.8678 | 18.5531 |
| u_cam_ref | [MEASURED] độ lặp camera tham chiếu | 0.5869 | 0.0839 | 1.1838 |
| u_total_eval | [MIXED + MEASURED u_cam_ref] | 4.3264 | 1.9090 | 9.2951 |

Theo 3 cụm D6, D9, C3 (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_lm (+u_map 1,5m) | u_comp | u_c | U (k=2) | u_cam_ref | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 1.227 / 2.179 / 2.702 | 1.671 / 0.575 / 6.452 | 1.486 / 1.054 / 2.130 | 0.372 / 0.282 / 0.860 | 3.970 / 1.155 / 4.508 | 9.572 / 0.948 / 14.434 | 2.121 / 2.080 / 6.644 | 5.309 / 1.180 / 9.277 | 10.618 / 2.359 / 18.553 | 0.587 / 0.000 / 0.587 | 5.341 / 1.171 / 9.295 |
| D9 | 4 | 0.146 / 0.057 / 0.176 | 0.906 / 0.242 / 1.132 | 1.530 / 0.193 / 1.558 | 0.404 / 0.236 / 0.525 | 2.983 / 0.431 / 4.538 | 10.112 / 3.555 / 13.683 | 1.272 / 3.172 / 7.028 | 3.671 / 1.444 / 8.547 | 7.343 / 2.887 / 17.094 | 0.671 / 0.000 / 0.671 | 3.732 / 1.431 / 8.573 |
| C3 | 2 | 0.565 / 0.002 / 0.567 | 0.920 / 0.001 / 0.921 | 0.210 / 0.007 / 0.216 | 0.212 / 0.008 / 0.220 | 0.850 / 0.018 / 0.868 | 3.765 / 0.097 / 3.862 | 0.424 / 0.053 / 0.476 | 1.500 / 0.017 / 1.517 | 2.999 / 0.034 / 3.034 | 1.184 / 0.000 / 1.184 | 1.911 / 0.013 / 1.924 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 7.8 / 14.7 / 22.9 | 10.5 / 4.7 / 51.8 | 4.1 / 2.0 / 8.7 | 0.4 / 0.3 / 2.1 | 41.9 / 11.4 / 92.2 | 20.9 / 19.0 / 55.4 |
| D9 | 0.1 / 0.0 / 0.2 | 5.2 / 1.3 / 6.7 | 12.1 / 14.2 / 19.4 | 1.3 / 1.8 / 2.3 | 63.6 / 24.6 / 73.2 | 16.7 / 40.6 / 66.9 |
| C3 | 14.8 / 0.1 / 14.9 | 39.2 / 0.1 / 39.3 | 2.0 / 0.1 / 2.2 | 2.1 / 0.2 / 2.3 | 33.5 / 1.5 / 34.9 | 8.4 / 2.0 / 10.5 |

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
| marker_measured | [MEASURED] | 4.0997 | 0.1210 | -0.2595 | `[0.05375191232983467, 0.02721999970892852, 0.016730378576367944]` |
| uniform_4.1pct_ASSUMED | [ASSUMED] | 3.9692 | -0.0825 | -0.6855 | `[0.041, 0.041, 0.041]` |
