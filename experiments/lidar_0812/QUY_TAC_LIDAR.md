# Quy tắc phép thử tỷ lệ độ sâu trên DIODE (ghi 08/12/2026, TRƯỚC khi chạy mô hình)

Người dùng duyệt chạy trên Colab CLI. Không sửa quy tắc này sau khi đã thấy sai số; nếu buộc phải đổi (lỗi chạy), ghi rõ ở mục "Thay đổi" cuối tệp.

## Dữ liệu
- DIODE validation, phần outdoor: 3 cảnh, 10 lượt quét, 446 ảnh 1024×768, độ sâu từ máy quét laser FARO. Giấy phép MIT.
- Tải từ http://diode-dataset.s3.amazonaws.com/val.tar.gz, kiểm MD5 5c895d09201b88973c8fe4552a67dd85 (ghi trên diode-dataset.org).
- Mỗi lượt quét lấy 10 ảnh (ngẫu nhiên, hạt giống 20261208) trong số ảnh chọn được bộ điểm hợp lệ; thiếu thì lấy hết.

## Chọn 3 điểm (chỉ dùng LiDAR, không dùng đầu ra mô hình)
- Mỗi điểm ở một phần ba chiều ngang (trái, giữa, phải); hàng trong khoảng 20%–90% chiều cao.
- Cửa sổ 7×7 quanh điểm đều hợp lệ theo mặt nạ, (max − min)/trung vị ≤ 5%, trung vị ≥ 5 m.
- Ba điểm có d_max/d_min ≥ 1,2. Thử tối đa 3000 lần, không được thì bỏ ảnh.

## Loại độ sâu của DIODE (tài liệu không nói rõ là trục quang hay dọc tia)
- Quyết định trước khi chạy mô hình, chỉ từ LiDAR: trên các cửa sổ 160×160 phẳng, khớp 1/z = a·x + b·y + c theo hai giả thuyết. Giả thuyết nào có sai số khớp nhỏ hơn ở ≥ 70% cửa sổ thì dùng. Không đạt thì báo cáo cả hai.

## Mô hình (cùng mã và cùng đường tiền xử lý với 8 ảnh: ảnh thu về cạnh dài 768)
- `day_du`: FP32, đủ 35 mảnh, đủ khối, không nén token.
- `p24_late`: bản đề xuất (INT8 x86, CPU).
- `p6_early`: bản 6 khối (INT8 x86, CPU).
- Đối chứng: độ sâu hằng.
- Nếu không xin được GPU: `day_du` chạy CPU trên 2 ảnh đầu của mỗi lượt quét (20 ảnh), hai bản nén vẫn chạy đủ.

## Thước đo
- Mỗi ảnh: x_i = ln(z_dự đoán / z_LiDAR) tại 3 điểm; sai số = căn trung bình bình phương của (x_i − trung bình x). Cùng cách tính với 15 và 8 ảnh của bài.
- Báo trung vị và trung bình theo ảnh. Khoảng 95% của hiệu theo cặp: lấy lại mẫu theo lượt quét (10 cụm), 10 000 lần, hạt giống 20261208.

## Tiêu chí đặt trước
- A. DIODE dùng được để phân biệt: `day_du` tốt hơn độ sâu hằng (khoảng 95% của hiệu nằm hẳn dưới 0). Không đạt thì không kết luận gì về bản nén.
- B. "Bản đề xuất giữ tỷ lệ độ sâu": `p24_late` tốt hơn độ sâu hằng (khoảng 95% dưới 0) VÀ trung vị sai số ≤ 1,5 lần của `day_du`.
- C. "Bản 6 khối mất tỷ lệ": khoảng 95% của hiệu `p6_early` − độ sâu hằng chứa 0 hoặc nằm trên 0.
- Báo cáo kết quả dù đạt hay không. Phụ (mô tả): nhóm ảnh có cả 3 điểm ≥ 15 m.

## Giới hạn biết trước
- Cự ly của DIODE phần lớn ngắn hơn cự ly cây trong bài (26–87 m); điểm được chọn tự động, không phải gốc cây.
- Ảnh trong cùng lượt quét không độc lập.

## Thay đổi
(chưa có)
