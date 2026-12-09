# Quét độ cao H và góc nghiêng ROLL — Bản v2 (tọa độ 2023)

Sai số ngang so với camera tham chiếu 2023; mỗi ô là trung bình / trung vị (m) trên 15 ảnh. Hai bộ giải được báo riêng.

## W1_p24_late

### (a) Lệch độ cao H

| ΔH (m) | Trung bình (m) | Trung vị (m) |
|---:|---:|---:|
| +0.00 | 4.4365 | 3.9250 |
| +0.25 | 4.5080 | 3.8941 |
| -0.25 | 4.3832 | 3.9550 |
| +0.50 | 4.5830 | 3.8623 |
| -0.50 | 4.3919 | 3.9841 |
| +1.00 | 4.7387 | 3.8977 |
| -1.00 | 4.6299 | 4.0404 |
| +2.00 | 5.0818 | 4.1067 |
| -2.00 | 5.4550 | 4.1698 |

### (b) Nghiêng ROLL (xoay 2D quanh tâm ảnh)

| Trục | Góc (°) | Trung bình (m) | Trung vị (m) |
|---|---:|---:|---:|
| roll | 0 | 4.4365 | 3.9250 |
| roll | 1 | 4.5655 | 3.5905 |
| roll | 2 | 4.7858 | 3.4522 |
| roll | 5 | 7.6927 | 4.2829 |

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
