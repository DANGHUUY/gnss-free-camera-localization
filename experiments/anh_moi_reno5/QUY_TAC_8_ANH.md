# Quy tắc chấm 8 ảnh Reno5 (viết 07/12/2026, tối)

## Đã thấy gì trước khi viết
- `ket_qua_colab\p24_late.zip` đã tải về lúc 20:46. Khi viết tệp này, phiên Claude **chưa mở** nó.
- Người dùng hoặc người kiểm đã xem sai số của bản đề xuất chưa: ______ (người dùng điền).
- Sai số **PnP-H0** trên 8 ảnh **đã xem rồi** (0,59–4,37 m, lượt soát đầu vào). Vì vậy 8 ảnh này không mù với đối chứng.

## Khóa, không đổi sau khi mở
- Cấu hình `p24_late` (Colab x86, đúng gói `COLAB_8_ANH.zip`), bộ giải W1 hiện có.
- Điểm gốc cây `diem_goc_cay.json`; cây D9_B, D9_C, D6_1 (ghim 2023); camera = trung bình 5 lần ghim; H = 13,65 m; f = 3490 px; tâm ảnh giữa; không bù méo (bù méo chỉ báo thêm như phép thử độ nhạy).
- Không bỏ ảnh nào.

## Báo cáo
- Đủ 8 ảnh, theo từng vị trí: W1 + p24_late, PnP-H0, PnP-Hr, W1 độ sâu hằng. TB, trung vị, lớn nhất.
- Bảng riêng, không gộp với 15 ảnh cũ (15 ảnh cũ là tập đã dùng để chọn cấu hình).
- Không kết luận hơn hay kém giữa các phương pháp: chỉ 2 vị trí.

## Bất định (kiểm ngoài mẫu)
- Nén: σ = 0,033 trên log tỷ lệ độ sâu, độc lập từng mốc, lấy từ 15 ảnh cũ (Pi so FP32). Không dùng FP32 của 8 ảnh mới để đặt lại.
- Độ cao σ = 0,15 m; điểm ảnh σ = 8 px (giả định); tiêu cự σ = 35 px, khoảng 1% (giả định, do lấy nét gần khi hiệu chuẩn); tọa độ cây theo độ lặp ghim từng cây.
- Roll báo cả ba mức σ = 0,5°, 1°, 2°; mức chính là 2° (giống bảng cũ).
- Camera tham chiếu: độ tản ghim 0,48 m (vị trí 1), 0,42 m (vị trí 2), báo riêng.

## Tiêu chí (đặt trước)
- Độ phủ: số ảnh có sai số ≤ 2·u_c. Đạt nếu ≥ 6/8; không đạt nếu < 5/8; 5/8 là chưa rõ.
- Mức sai số: trung vị của đề xuất trên 8 ảnh ≤ 7,84 m (gấp đôi 3,92 m của 15 ảnh cũ trên Pi) thì coi là cùng bậc.
- Kết quả xấu cũng báo.

## Giới hạn
- Vị trí 1 chỉ cách chỗ chụp D9 cũ khoảng 10 m, và dùng chung cây B, C, 1: không độc lập hoàn toàn.
- 8 ảnh mới chạy trên x86, không có Pi: không kiểm được độ lệch Pi–x86.
