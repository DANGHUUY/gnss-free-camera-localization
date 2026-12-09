# Quét độ cao H và góc nghiêng ROLL — Bản v2 (tọa độ 2023)

Sai số ngang so với camera tham chiếu 2023; mỗi ô là trung bình / trung vị (m) trên 15 ảnh. Hai bộ giải được báo riêng.

## W1_p24_late

### (a) Lệch độ cao H

| ΔH (m) | Trung bình (m) | Trung vị (m) |
|---:|---:|---:|
| +0.00 | 5.2621 | 3.0629 |
| +0.25 | 5.3600 | 3.0982 |
| -0.25 | 5.1663 | 3.0332 |
| +0.50 | 5.4572 | 3.5503 |
| -0.50 | 5.0881 | 3.0049 |
| +1.00 | 5.6415 | 4.1291 |
| -1.00 | 5.1989 | 2.9521 |
| +2.00 | 5.9837 | 4.9475 |
| -2.00 | 5.8378 | 3.9033 |

### (b) Nghiêng ROLL (xoay 2D quanh tâm ảnh)

| Trục | Góc (°) | Trung bình (m) | Trung vị (m) |
|---|---:|---:|---:|
| roll | 0 | 5.2621 | 3.0629 |
| roll | 1 | 5.4544 | 3.4301 |
| roll | 2 | 5.7524 | 3.9734 |
| roll | 5 | 8.6765 | 5.4562 |

## PnP-H0

### (a) Lệch độ cao H

| ΔH (m) | Trung bình (m) | Trung vị (m) |
|---:|---:|---:|
| +0.00 | 4.6916 | 3.4557 |
| +0.25 | 4.8362 | 3.8259 |
| -0.25 | 4.5536 | 3.6816 |
| +0.50 | 4.9882 | 3.9827 |
| -0.50 | 4.4228 | 3.5803 |
| +1.00 | 5.3151 | 4.2777 |
| -1.00 | 4.2060 | 3.3767 |
| +2.00 | 6.0488 | 6.0515 |
| -2.00 | 4.3545 | 2.9609 |

### (b) Nghiêng ROLL (xoay 2D quanh tâm ảnh)

| Trục | Góc (°) | Trung bình (m) | Trung vị (m) |
|---|---:|---:|---:|
| roll | 0 | 4.6916 | 3.4557 |
| roll | 1 | 6.9901 | 5.1918 |
| roll | 2 | 10.4894 | 8.9799 |
| roll | 5 | 21.5614 | 16.5094 |

Ghi chú: bản v2 chỉ quét ROLL bằng phép quay 2D quanh tâm ảnh (không quét pitch giả lập trùng phép quay 2D như bản v1). W1 giữ giới hạn roll mềm ±0,35 rad; PnP-H0 khóa roll = 0.
