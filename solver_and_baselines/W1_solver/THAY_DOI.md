# W1 solver: chỉ chứa file đã sửa

Chỉ có **một file** khác bản V7 Plus 2: `app\google_colab_v3.py`.
Không có checkpoint, dữ liệu hay runtime. Muốn chạy thì chép file này đè lên `app\google_colab_v3.py` của gói V7 Plus 2 (bản gốc nên sao lưu trước).

| | SHA-256 (12 ký tự đầu) |
|---|---|
| Gốc (V7 Plus 2, giống nhau ở 5 bản chép) | 1E2F5D105401 |
| W1 solver (có bản vá A) | 4BE4E6E0FDA4 |

## Thay đổi (7 dòng, hai chỗ)
Bộ giải thêm điểm khởi tạo ở giai đoạn 2. Vòng cũ (24 hướng, bán kính lấy từ giai đoạn 1) giữ nguyên. Thêm 5 vòng nữa quanh trọng tâm các mốc, bán kính bằng 0,5, 1, 2, 4, 8 lần khoảng cách xa nhất giữa hai mốc, mỗi vòng 24 hướng. Bộ lọc nửa mặt phẳng vẫn áp dụng. Không dùng đáp án vị trí thật.

- Dòng 2986-2989: bộ giải chính (3 mốc và từ 4 mốc trở lên).
- Dòng 3495-3497: bộ giải bỏ-một-mốc.

Giai đoạn 1, công thức điểm phạt, giới hạn góc và mọi thứ khác không đổi.

## Đã kiểm
- Chạy lại 3336 lượt giải trên mọi bộ ảnh trong Bảng 2, 3, 4 (hai độ cao). Bản gốc tái lập đúng 12 số đối chiếu.
- 834 lượt so với bản gốc: 0 lượt điểm phạt cao hơn, 8 lượt thấp hơn.
- Số đổi: chỉ ba dòng 24 block ở Bảng 3 (không nén 10,81 → 5,14; nén muộn 10,52 → 4,85; nén sớm 21,68 → 10,40). Các dòng khác không đổi.
- Chưa đo trên Raspberry Pi thật. Số liệu và cách ước lượng ở báo cáo trong `bài báo\paper-workspace\output\phan_bien\bo_giai_test\BAO_CAO_NGAN.md`.

## Còn hạn chế
Giai đoạn 1 vẫn có thể cho khoảng cách vô lý ở vài ảnh. Bản vá chỉ giúp giai đoạn 2 không bị kẹt vì điều đó, chưa sửa nguyên nhân.
Bản vá được tìm ra sau khi xem kết quả trên chính các ảnh này, nên chưa phải kiểm chứng độc lập.

Mã nguồn thử nghiệm và cách chạy lại: `bài báo\paper-workspace\output\phan_bien\bo_giai_test\03_ban_sua\tao_ban_sua.py`.
Dòng chú thích trong mã có nhắc `QUY_TAC.md`; file đó nằm ở thư mục `bo_giai_test`, không nằm ở đây.
