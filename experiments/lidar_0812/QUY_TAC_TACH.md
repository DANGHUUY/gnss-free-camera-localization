# Phép tách từng thao tác trên DIODE (ghi 08/12/2026, TRƯỚC khi chạy)

Làm SAU khi đã thấy kết quả chính (mục 58), nên đây là phân tích mô tả, không phải kiểm định đặt trước cho kết quả chính. Dùng đúng 100 ảnh và 3 điểm đã chọn (`chon.json`), cùng thước đo.

## Chuỗi (mỗi bước thêm một thao tác vào bước trước)
1. `day_du`: 35 mảnh, bộ mã hóa ảnh 24 khối, FP32, không nén (đã có).
2. `buoc2`: chỉ mảnh toàn cảnh.
3. `buoc3`: thêm cắt bộ mã hóa ảnh còn khối 0 và 23.
4. `fp32_late`: thêm nén token muộn.
5. `p24_late`: thêm INT8 (đã có, CPU x86).
Bộ mã hóa mảnh giữ 24 khối ở mọi bước. Bước 2–4 chạy FP32 trên GPU T4.

## Kiểm
- Số mảnh và số khối của từng bước phải đúng như trên.
- `fp32_late` chạy thêm trên CPU cho 5 ảnh đầu, để biết đổi GPU→CPU lệch độ sâu bao nhiêu (bước 5 gộp INT8 với đổi thiết bị).

## Báo cáo
- Trung vị và TB sai số tỷ lệ của từng bước; hiệu theo cặp giữa hai bước liền nhau, khoảng 95% lấy lại mẫu theo lượt quét (10 000 lần, hạt giống 20261208); cả nhóm 30 ảnh ≥ 15 m.
- Một bước "có ảnh hưởng" nếu khoảng 95% của hiệu không chứa 0.
- Phần đóng góp của mỗi thao tác phụ thuộc thứ tự thêm; phải ghi rõ điều này. Không đổi chuỗi sau khi thấy số.
