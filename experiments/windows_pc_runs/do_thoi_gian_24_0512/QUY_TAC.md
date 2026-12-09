# Đo lặp thời gian bản 24 khối nén muộn trên Colab CPU (05/12/2026, viết TRƯỚC khi đo)

- Hai bản: `p24_late` (24 khối nén muộn) và `p6_early` (6 khối nén sớm, đã đo thật trên Pi). Thiết lập mô hình giữ nguyên `ba_moc_colab\chay_ba_moc.py` (INT8 x86, 2 luồng).
- 15 ảnh bộ A, điểm chấm nhãn xanh.
- 2 phiên Colab CPU độc lập. Mỗi phiên 5 vòng; mỗi vòng chạy mỗi bản trong một tiến trình riêng (1 lượt khởi động bỏ đi + 15 ảnh), đổi thứ tự hai bản giữa các vòng. Tổng 75 lượt đo mỗi bản mỗi phiên.
- Đại lượng chính: `inflight_drone_latency_sec` (một ảnh, không gồm nạp mô hình và khởi động). Ghi thêm thời gian đồng hồ quanh `run_pipeline`, thời gian giải hình học, RSS đỉnh tiến trình, loại CPU.
- Báo: trung vị, khoảng 25–75%, min–max mỗi bản mỗi phiên; tỷ số trung vị 24/6.
- Quy đổi Pi 5 (ƯỚC TÍNH, không phải đo): trung vị Pi của bản 6 khối ngày 26/11 (30 lượt, `V7_Plus2_RaspberryPi5\results\20261126_122739_691933`, trường `inflight_s`) nhân tỷ số 24/6 đo ở đây. Giả định tỷ số trên Pi giống Colab, chưa được kiểm (Pi: ARM, QNNPACK, 4 luồng; Colab: x86, 2 luồng).
- Kiểm kèm: độ sâu tại mốc có giống nhau giữa các vòng và giữa hai phiên không.
