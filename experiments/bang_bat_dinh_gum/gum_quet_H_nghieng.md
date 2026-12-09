# Quét độ cao và nghiêng

Sai số ngang so với camera tham chiếu mới; mỗi ô là trung bình / trung vị (m), trên 15 ảnh. Hai bộ giải được báo riêng.

## W1_p24_late

### (a) Lệch H

| ΔH (m) | Trung bình (m) | Trung vị (m) |
|---:|---:|---:|
| +0.00 | 5.7106 | 3.4635 |
| +0.25 | 5.7358 | 3.4332 |
| -0.25 | 5.7114 | 3.4931 |
| +0.50 | 5.7829 | 3.8247 |
| -0.50 | 5.7432 | 3.5221 |
| +1.00 | 5.9205 | 4.3175 |
| -1.00 | 5.9020 | 3.5785 |
| +2.00 | 6.3265 | 5.8650 |
| -2.00 | 6.5110 | 4.3470 |

### (b) Nghiêng quanh từng trục

| Trục | Góc tuyệt đối (°) | Trung bình (m) | Trung vị (m) |
|---|---:|---:|---:|
| roll | 0 | 5.7106 | 3.4635 |
| roll | 1 | 5.7950 | 3.5712 |
| roll | 2 | 6.0603 | 3.8293 |
| roll | 5 | 9.4680 | 5.5734 |
| pitch | 0 | 5.7106 | 3.4635 |
| pitch | 1 | 5.7950 | 3.5712 |
| pitch | 2 | 6.0603 | 3.8293 |
| pitch | 5 | 9.4680 | 5.5734 |

## PnP-H0

### (a) Lệch H

| ΔH (m) | Trung bình (m) | Trung vị (m) |
|---:|---:|---:|
| +0.00 | 6.0718 | 5.3031 |
| +0.25 | 6.1956 | 5.6270 |
| -0.25 | 5.9544 | 4.7671 |
| +0.50 | 6.3239 | 5.6393 |
| -0.50 | 5.8462 | 4.2379 |
| +1.00 | 6.5897 | 5.2986 |
| -1.00 | 5.6781 | 4.1199 |
| +2.00 | 7.1441 | 7.0786 |
| -2.00 | 5.7236 | 4.0367 |

### (b) Nghiêng quanh từng trục

| Trục | Góc tuyệt đối (°) | Trung bình (m) | Trung vị (m) |
|---|---:|---:|---:|
| roll | 0 | 6.0718 | 5.3031 |
| roll | 1 | 7.6811 | 5.3967 |
| roll | 2 | 10.7400 | 7.4939 |
| roll | 5 | 21.8891 | 17.3794 |
| pitch | 0 | 6.0718 | 5.3031 |
| pitch | 1 | 7.6811 | 5.3967 |
| pitch | 2 | 10.7400 | 7.4939 |
| pitch | 5 | 21.8891 | 17.3794 |

Nghiêng giả lập roll/pitch đều dùng phép quay 2D quanh tâm ảnh trích từ `chay_colab.py`; pitch là proxy nghiêng ảnh theo đúng phép quay mặt phẳng, không phải mô hình phối cảnh camera. Mỗi trục được quét riêng. W1 giữ roll mềm ±0,35 rad; PnP-H0 khóa roll=0.
