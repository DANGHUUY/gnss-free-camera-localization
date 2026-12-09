# Ngân sách bất định GUM Supplement 1

Mỗi ước lượng dùng M=2000 mẫu. Mỗi u là độ không đảm bảo chuẩn theo RMS ngang `sqrt(var(E)+var(N))`, tính quanh trung bình Monte Carlo. Bias E/N so với nghiệm danh định được ghi riêng trong CSV.
Tỷ phần phương sai OAT = u_j²/Σu_k² cho từng ảnh. Tỷ phần chỉ mô tả ngân sách OAT.

## W1_p24_late, A_MEASURED_0.15m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.0813 | 0.2107 | 0.3830 |
| u_tilt | [ASSUMED] | 2.1972 | 1.5294 | 15.2694 |
| u_pixel | [ASSUMED] | 1.1743 | 0.7943 | 2.7327 |
| u_focal | [ASSUMED] | 0.3640 | 0.2689 | 0.7009 |
| u_landmark | [ASSUMED composite; u_pin [PLACEHOLDER, CHƯA ĐO], u_map [ASSUMED]] | 12.6562 | 3.2795 | 19.9520 |
| u_comp | [MEASURED] | 1.4901 | 3.1253 | 7.5168 |
| u_c | [MIXED: MEASURED + ASSUMED] | 12.5530 | 4.5473 | 21.7051 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 25.1059 | 9.0945 | 43.4102 |
| u_cam_ref | [MEASURED] | 0.5869 | 0.0419 | 0.6708 |
| u_total_eval | [MIXED + measured camera reference] | 12.5667 | 4.5428 | 21.7130 |

Theo cụm (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp | u_c | U | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0.147 / 0.268 / 0.383 | 2.409 / 1.323 / 15.269 | 1.174 / 0.617 / 2.733 | 0.407 / 0.267 / 0.701 | 12.862 / 1.710 / 19.952 | 1.685 / 2.568 / 5.099 | 13.056 / 2.389 / 21.705 | 26.111 / 4.778 / 43.410 | 13.069 / 2.387 / 21.713 |
| D9 | 4 | 0.032 / 0.002 / 0.034 | 1.663 / 1.250 / 4.015 | 1.400 / 0.395 / 1.558 | 0.407 / 0.234 / 0.522 | 14.438 / 4.362 / 18.194 | 2.223 / 4.612 / 7.517 | 15.604 / 6.419 / 19.584 | 31.208 / 12.838 / 39.168 | 15.619 / 6.413 / 19.595 |
| khac | 2 | 0.083 / 0.002 / 0.085 | 1.473 / 0.008 / 1.481 | 0.277 / 0.012 / 0.289 | 0.202 / 0.007 / 0.209 | 6.364 / 0.079 / 6.443 | 0.644 / 0.093 / 0.736 | 6.742 / 0.110 / 6.852 | 13.484 / 0.221 / 13.705 | 6.742 / 0.110 / 6.852 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 0.0 / 0.1 / 0.1 | 3.0 / 4.5 / 38.6 | 0.7 / 0.9 / 1.6 | 0.1 / 0.0 / 0.3 | 93.3 / 7.4 / 99.2 | 1.8 / 3.8 / 6.5 |
| D9 | 0.0 / 0.0 / 0.0 | 1.2 / 1.0 / 4.0 | 0.9 / 1.1 / 1.5 | 0.1 / 0.1 / 0.2 | 94.9 / 7.4 / 97.3 | 2.9 / 7.7 / 13.9 |
| khac | 0.0 / 0.0 / 0.0 | 5.0 / 0.1 / 5.1 | 0.2 / 0.0 / 0.2 | 0.1 / 0.0 / 0.1 | 93.7 / 0.4 / 94.1 | 1.0 / 0.3 / 1.3 |

## W1_p24_late, B_ASSUMED_1.0m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.5356 | 1.4088 | 2.4970 |
| u_tilt | [ASSUMED] | 2.2437 | 1.6835 | 15.0903 |
| u_pixel | [ASSUMED] | 1.1825 | 0.8085 | 2.6988 |
| u_focal | [ASSUMED] | 0.3597 | 0.2710 | 0.7287 |
| u_landmark | [ASSUMED composite; u_pin [PLACEHOLDER, CHƯA ĐO], u_map [ASSUMED]] | 12.5267 | 3.9944 | 20.1005 |
| u_comp | [MEASURED] | 1.5025 | 3.2091 | 7.6281 |
| u_c | [MIXED: MEASURED + ASSUMED] | 12.9428 | 4.4205 | 21.7765 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 25.8856 | 8.8410 | 43.5531 |
| u_cam_ref | [MEASURED] | 0.5869 | 0.0419 | 0.6708 |
| u_total_eval | [MIXED + measured camera reference] | 12.9561 | 4.4161 | 21.7844 |

Theo cụm (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp | u_c | U | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0.959 / 1.849 / 2.497 | 2.438 / 1.468 / 15.090 | 1.182 / 0.628 / 2.699 | 0.409 / 0.244 / 0.729 | 13.218 / 2.645 / 20.100 | 1.646 / 2.622 / 4.836 | 13.052 / 2.246 / 21.777 | 26.103 / 4.492 / 43.553 | 13.065 / 2.244 / 21.784 |
| D9 | 4 | 0.223 / 0.020 / 0.230 | 1.831 / 1.462 / 3.742 | 1.390 / 0.402 / 1.559 | 0.405 / 0.246 / 0.527 | 14.881 / 5.002 / 17.376 | 2.261 / 4.699 / 7.628 | 15.417 / 6.050 / 20.068 | 30.835 / 12.100 / 40.135 | 15.433 / 6.044 / 20.079 |
| khac | 2 | 0.562 / 0.004 / 0.565 | 1.464 / 0.009 / 1.473 | 0.281 / 0.012 / 0.293 | 0.205 / 0.009 / 0.214 | 6.469 / 0.105 / 6.575 | 0.624 / 0.081 / 0.705 | 6.710 / 0.145 / 6.856 | 13.421 / 0.290 / 13.711 | 6.710 / 0.145 / 6.856 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 0.7 / 2.9 / 3.4 | 3.2 / 3.4 / 39.9 | 0.8 / 0.8 / 1.6 | 0.1 / 0.0 / 0.3 | 91.9 / 6.0 / 99.2 | 1.8 / 3.6 / 6.7 |
| D9 | 0.0 / 0.0 / 0.0 | 1.4 / 1.2 / 3.7 | 1.0 / 1.1 / 1.5 | 0.1 / 0.2 / 0.2 | 95.0 / 7.5 / 97.3 | 2.7 / 7.8 / 15.5 |
| khac | 0.7 / 0.0 / 0.7 | 4.8 / 0.2 / 5.0 | 0.2 / 0.0 / 0.2 | 0.1 / 0.0 / 0.1 | 93.3 / 0.5 / 93.8 | 0.9 / 0.3 / 1.1 |

## PnP-H0, A_MEASURED_0.15m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 0.2142 | 0.2075 | 0.3447 |
| u_tilt | [ASSUMED] | 9.4297 | 9.0302 | 17.8494 |
| u_pixel | [ASSUMED] | 1.0847 | 0.7087 | 2.2508 |
| u_focal | [ASSUMED] | 0.2662 | 0.1977 | 0.5756 |
| u_landmark | [ASSUMED composite; u_pin [PLACEHOLDER, CHƯA ĐO], u_map [ASSUMED]] | 7.0373 | 2.0223 | 9.9591 |
| u_c | [MIXED: MEASURED + ASSUMED] | 11.7078 | 5.9683 | 18.6966 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 23.4155 | 11.9365 | 37.3932 |
| u_cam_ref | [MEASURED] | 0.5869 | 0.0419 | 0.6708 |
| u_total_eval | [MIXED + measured camera reference] | 11.7270 | 5.9621 | 18.7058 |

Theo cụm (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp | u_c | U | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0.232 / 0.093 / 0.345 | 11.160 / 9.368 / 17.849 | 0.566 / 0.650 / 2.251 | 0.264 / 0.117 / 0.576 | 7.739 / 1.540 / 8.800 | — (PnP-H0 không dùng z) | 12.086 / 4.738 / 18.697 | 24.171 / 9.475 / 37.393 | 12.100 / 4.732 / 18.706 |
| D9 | 4 | 0.145 / 0.237 / 0.297 | 12.065 / 5.423 / 15.035 | 1.220 / 0.062 / 1.285 | 0.398 / 0.246 / 0.527 | 8.354 / 2.731 / 9.959 | — (PnP-H0 không dùng z) | 14.492 / 5.876 / 18.028 | 28.983 / 11.753 / 36.056 | 14.508 / 5.870 / 18.040 |
| khac | 2 | 0.083 / 0.000 / 0.083 | 2.338 / 0.002 / 2.340 | 0.286 / 0.006 / 0.292 | 0.227 / 0.002 / 0.229 | 5.447 / 0.054 / 5.501 | — (PnP-H0 không dùng z) | 5.886 / 0.053 / 5.939 | 11.773 / 0.105 / 11.878 | 5.886 / 0.053 / 5.939 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 0.0 / 0.1 / 0.1 | 75.9 / 51.3 / 92.8 | 0.3 / 1.1 / 1.5 | 0.0 / 0.1 / 0.1 | 23.9 / 50.6 / 64.2 | — |
| D9 | 0.0 / 0.0 / 0.0 | 66.6 / 5.6 / 69.4 | 0.7 / 0.5 / 1.1 | 0.1 / 0.2 / 0.2 | 32.5 / 4.9 / 36.7 | — |
| khac | 0.0 / 0.0 / 0.0 | 15.5 / 0.2 / 15.7 | 0.2 / 0.0 / 0.2 | 0.1 / 0.0 / 0.1 | 84.1 / 0.2 / 84.3 | — |

## PnP-H0, B_ASSUMED_1.0m

Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).

| Đại lượng | Nhãn | Trung vị | IQR | Max |
|---|---|---:|---:|---:|
| u_H | [MEASURED] A / [ASSUMED] B | 1.4749 | 1.4127 | 2.2393 |
| u_tilt | [ASSUMED] | 9.3954 | 9.3043 | 17.5588 |
| u_pixel | [ASSUMED] | 1.0915 | 0.7227 | 2.3346 |
| u_focal | [ASSUMED] | 0.2724 | 0.1952 | 0.5672 |
| u_landmark | [ASSUMED composite; u_pin [PLACEHOLDER, CHƯA ĐO], u_map [ASSUMED]] | 7.1927 | 1.9970 | 9.8874 |
| u_c | [MIXED: MEASURED + ASSUMED] | 11.6616 | 6.2888 | 18.5885 |
| U (k=2) | [MIXED: MEASURED + ASSUMED] | 23.3232 | 12.5777 | 37.1770 |
| u_cam_ref | [MEASURED] | 0.5869 | 0.0419 | 0.6708 |
| u_total_eval | [MIXED + measured camera reference] | 11.6809 | 6.2826 | 18.5978 |

Theo cụm (trung vị / IQR / max, m):

| Cụm | n | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp | u_c | U | u_total_eval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 1.630 / 0.631 / 2.239 | 11.124 / 9.217 / 17.559 | 0.577 / 0.661 / 2.335 | 0.256 / 0.118 / 0.567 | 7.555 / 1.421 / 8.765 | — (PnP-H0 không dùng z) | 12.233 / 5.148 / 18.589 | 24.465 / 10.296 / 37.177 | 12.247 / 5.143 / 18.598 |
| D9 | 4 | 1.005 / 1.625 / 1.977 | 12.323 / 6.048 / 15.668 | 1.222 / 0.089 / 1.289 | 0.387 / 0.229 / 0.514 | 8.475 / 2.646 / 9.887 | — (PnP-H0 không dùng z) | 14.809 / 6.456 / 18.261 | 29.619 / 12.913 / 36.523 | 14.825 / 6.449 / 18.274 |
| khac | 2 | 0.568 / 0.005 / 0.573 | 2.328 / 0.019 / 2.346 | 0.280 / 0.006 / 0.286 | 0.220 / 0.007 / 0.227 | 5.440 / 0.005 / 5.444 | — (PnP-H0 không dùng z) | 6.079 / 0.058 / 6.137 | 12.158 / 0.117 / 12.275 | 6.079 / 0.058 / 6.137 |

Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):

| Cụm | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp |
|---|---:|---:|---:|---:|---:|---:|
| D6 | 1.5 / 3.4 / 5.0 | 74.4 / 51.1 / 92.3 | 0.3 / 1.1 / 1.5 | 0.0 / 0.1 / 0.1 | 25.2 / 47.7 / 61.8 | — |
| D9 | 0.5 / 0.9 / 1.2 | 66.0 / 7.8 / 70.5 | 0.7 / 0.5 / 1.0 | 0.1 / 0.2 / 0.2 | 32.5 / 8.2 / 37.0 | — |
| khac | 0.9 / 0.0 / 0.9 | 15.3 / 0.2 / 15.5 | 0.2 / 0.0 / 0.2 | 0.1 / 0.0 / 0.1 | 83.5 / 0.2 / 83.7 | — |

## Ghi chú

- `u_comp` dùng [MEASURED] tỷ lệ lệch thực nghiệm theo từng mốc từ `z/sum(z)` của p24_late so với day_du; nhiễu độc lập từng mốc.
- Độ nhạy landmark dùng σ_pin=0,8 m [PLACEHOLDER, CHƯA ĐO] và σ_map=1,5 m [ASSUMED]; tổ hợp σ_tree=√(0,8²+1,5²)=1.700 m là giả định tổng hợp. Bảng nhạy thêm σ_tree = 0,5 / 1,0 / 2,0 m [ASSUMED].
- u_cam_ref riêng: D6 σE=0,14 m, σN=0,57 m; D9 σE=0,3 m, σN=0,6 m [MEASURED]. Cụm thứ ba chưa đo, tạm đặt 0. `u_total_eval = sqrt(u_c² + u_cam_ref²)`, không cộng u_cam_ref vào u_c.
- 4,1% đều chỉ là tùy chọn dự phòng [ASSUMED], chỉ dùng ở kiểm tra IMG20261023121101.
- Limitations: chưa mô hình hóa nhiễu của chính Depth Pro và nghiêng tòa nhà trên ảnh vệ tinh.

## Kiểm tra ảnh IMG20261023121101: u_comp theo từng mốc và đồng đều 4,1%

| Nhiễu | Nhãn | u_comp (m) | Bias E (m) | Bias N (m) | σ tương đối từng mốc |
|---|---|---:|---:|---:|---|
| marker_measured | [MEASURED] | 4.9228 | 0.1026 | -0.3921 | `[0.055500806616822995, 0.02932153631200063, 0.015998552418971856]` |
| uniform_4.1pct_ASSUMED | [ASSUMED] | 5.3016 | -0.2119 | -0.9349 | `[0.041, 0.041, 0.041]` |

Độ nhạy riêng của u_landmark với σ_tree=0,5 / 1,0 / 2,0 m [ASSUMED] có cột trên từng ảnh trong `gum_per_image.csv` và bảng chi tiết `gum_tree_sensitivity.csv`; chỉ nguồn GPS được lặp lại trong phân tích độ nhạy.
