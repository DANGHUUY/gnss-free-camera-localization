# Quy tắc nhận đúng cây trên 8 ảnh mới (ghi 07/12/2026, TRƯỚC khi chạy)

**Thêm sau khi chạy bản 10 cây (kết quả theo quy tắc này: 0/8 cho mọi nguồn, KHÔNG ĐẠT, vẫn giữ):** chạy thêm bản đồ đúng H2 gốc, là danh mục 7 cây khu D9 (D9_A, B, C, D6_1 dùng ghim 2023; 3 cây còn lại dùng tọa độ danh mục). Cùng tiêu chí. Ghi rõ là chạy sau khi đã thấy kết quả 10 cây.

- Cách chấm giữ nguyên H2 (03/12): PnP-H0 cho từng phép gán, G = e_px², G+D cộng (e_D/0,10)².
- Bản đồ ứng viên: cả 10 cây ghim 2023 (D6_1…7, D9_A, B, C), 720 phép gán mỗi ảnh. Khác H2 gốc (7–8 cây): khó hơn.
- Không dùng vị trí biết trước. Không bỏ ảnh.
- Đạt cho 24 muộn: top-1 của G+D hơn G ít nhất 2/8 (3/15 quy đổi), làm hỏng không quá 1 ảnh, và độ sâu hằng không đạt cùng mức.
- Báo kèm FP32 đầy đủ và độ sâu lý tưởng (cận trên, dùng GT).
- Giới hạn: 8 ảnh chỉ từ 2 vị trí, cùng 3 cây, nên gần như chỉ có 2 mẫu độc lập.
- Không gộp với 15 ảnh cũ để chấm: kết quả cũ đã biết (bộ A đã hơn 5/15), gộp lại thì ngưỡng người kiểm đề nghị (5/23) đạt sẵn.
