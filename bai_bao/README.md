# Bài báo

**Định vị camera không phụ thuộc GNSS từ một ảnh bằng ước lượng độ sâu đơn thị giác chi phí tính toán thấp**

Bản thảo (chưa nộp), định dạng Word: `Định vị camera không phụ thuộc GNSS từ một ảnh bằng ước lượng độ sâu đơn thị giác chi phí tính toán thấp.docx`.

## Số liệu trong bài nằm ở đâu trong kho

| Nội dung trong bài | Nơi có trong kho |
|---|---|
| Bảng 1 và 2: thời gian, RAM, năng lượng trên Raspberry Pi 5; thời gian trên PC | `pi5_benchmark/ket_qua/` (`phan_tich_pi.txt`, các `tom_tat.txt`); số đo trên PC Windows ở `logs/windows_pc_runs/` |
| Bảng 3 và 4: sai lệch tỷ lệ độ sâu (15 ảnh, 8 ảnh kiểm, DIODE) | Mã tính DIODE và độ sâu của 8 ảnh kiểm chưa kèm theo kho này |
| Bảng 5: sai số vị trí, cột 120 bộ ba | `bo_120_bo_ba/` (kết quả đã lưu khớp bảng) |
| Bảng 5: cột 15 ảnh với độ sâu đo trên Pi 5 | `pi5_benchmark/ket_qua/phan_tich_pi.txt` |
| Bảng 5: cột 8 ảnh kiểm | Ảnh và mốc ở `data/`; mã chấm chưa kèm theo |
| Bộ giải W1 và các đối chứng PnP-H0, P3P | `app/`, `baselines/` |

Cách chạy, cấu trúc thư mục và giới hạn của kho nằm ở `README.md` ở thư mục gốc.