# Định vị camera không phụ thuộc GNSS từ một ảnh bằng ước lượng độ sâu đơn thị giác chi phí tính toán thấp

Mã nguồn và dữ liệu của bản thảo cùng tên (đang hoàn thiện).

## Phương pháp

Phương pháp ước lượng vị trí ngang của camera từ **một ảnh**, **ba vật mốc (cây) đánh dấu tay** đã biết tọa độ và **độ cao camera đã biết**, không dùng GNSS. Độ sâu theo mét lấy từ [Depth Pro](https://github.com/apple/ml-depth-pro) của Apple, được rút gọn lúc suy luận để chạy trên CPU hoặc Raspberry Pi 5, không huấn luyện lại:

- một mảnh toàn cảnh thay cho 35 mảnh,
- giữ 24 khối của bộ mã hóa mảnh và 2 khối của bộ mã hóa ảnh,
- nén token muộn,
- lượng tử hóa động INT8.

Bộ giải phi tuyến hai giai đoạn (W1) kết hợp độ sâu đã hiệu chỉnh tỷ lệ, khoảng cách giữa các cặp mốc và ràng buộc tia ngắm–trọng lực–độ cao. Kết quả được so với đối chứng không dùng độ sâu PnP-H0, đối chứng P3P và độ sâu hằng số.

Đóng góp chính là hiệu quả tính toán: Depth Pro rút gọn chạy được trên CPU và Raspberry Pi 5. Thử nghiệm định vị chưa cho thấy cải thiện đáng tin cậy so với PnP-H0.

## Đầu vào và đầu ra

- **Đầu vào:** một ảnh, vị trí pixel của ba mốc (cây) đánh dấu tay cùng tọa độ đã biết, và độ cao camera đã biết.
- **Đầu ra:** vị trí ngang của camera, so với giá trị tham chiếu (ghim trên ảnh vệ tinh).
- **Đối chứng:** PnP-H0 và P3P dùng các mốc mà không dùng độ sâu; độ sâu hằng số thay độ sâu Depth Pro bằng một giá trị chung.

Pixel các mốc ở vị trí D6 và D9 nằm trong `data/`; nội dung và lưu ý được mô tả ở `docs/DATA.md`.

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| `bai_bao/` | Bản thảo bài báo (Word) và bảng đối chiếu số liệu trong bài với nơi chứa trong kho |
| `app/` | `google_colab_v3.py`: Depth Pro với các tùy chọn rút gọn và bộ giải W1 hai giai đoạn (mã "V7 Pro", xem `docs/W1_PATCH.md`); `main_v3.py`: chương trình chạy dòng lệnh |
| `third_party/ml-depth-pro/` | Mã nguồn Depth Pro (bản gốc, kèm giấy phép) |
| `checkpoint/` | Đặt `depth_pro.pt` vào đây (không kèm theo, khoảng 1,8 GB), xem `checkpoint/README.md` |
| `configs/development_15/` | Mỗi ảnh phát triển một JSON: pixel mốc, tọa độ, độ cao camera, tiêu cự |
| `data/images/` | Toàn bộ ảnh kiểm thử: `development_15/` (15 ảnh ở D6 / D9 / C3), `d9_other/` (7 ảnh D9 khác), `heldout_reno5_8/` (8 ảnh kiểm), `iphone11_c2/` (ảnh iPhone 11 kèm mốc) |
| `data/` | `trees/` (danh mục tọa độ cây D6 và D9), `marks_d6/`, `marks_d9/`, `marks_reno5_8/` (pixel mốc đánh dấu tay), `campus_landmark_points.kml` |
| `baselines/` | Đối chứng PnP-H0 và P3P (`ma/phuong_phap.py`), đầu vào của 15 ảnh (`dau_vao/dau_vao.json`), giá trị tham chiếu, `tai_lap.py` để chạy lại bảng đối chứng |
| `pi5_benchmark/` | Đo trên Raspberry Pi 5: `do_pi.py`, `do.sh`, `HUONG_DAN.md` (hướng dẫn), bản sao riêng của quy trình và mã Depth Pro, `configs/`, kết quả đo trong `ket_qua/` |
| `bo_120_bo_ba/` | 120 bộ ba mốc của 15 ảnh phát triển (kết quả chính, Bảng 5): kết quả đã lưu `ket_qua_120_2023.txt/.json`, `ket_qua_p3p_120.txt/.json`, đầu vào `dau_vao_P3P_R_120_bo_20261203.json`, độ sâu 6 khối `p6_early_120_colab.json`, ghim bổ sung, và các tập lệnh tính (`tinh_*.py`) | Nhật ký chạy của các thí nghiệm trong bài: ảnh kiểm, kiểm tra độ sâu DIODE, ngân sách bất định, đo thời gian trên PC Windows và các lần chạy rút gọn khối |
| `docs/` | `DATA.md` (mô tả dữ liệu và lưu ý), `W1_PATCH.md` (một thay đổi so với bộ giải V7 Plus 2 gốc) |
| `requirements-analysis.txt`, `requirements-pi5.txt` | Thư viện Python cần cài |

Các thư mục thí nghiệm khác (kiểm tra DIODE, ngân sách bất định, mã chấm 8 ảnh kiểm) không có trong kho này, có thể cung cấp khi cần.

## Chạy thử nhanh (chỉ CPU, không cần trọng số)

Chạy từ thư mục gốc của kho:

```bash
pip install -r requirements-analysis.txt
cd baselines
python tai_lap.py S3
```

Kết quả của `tai_lap.py S3` (bộ mốc theo ảnh, mỗi ảnh một bộ ba, sai số ngang, trung bình / trung vị). **Đây là bộ mốc và độ sâu của bản trước, không phải các số của Bảng 5 trong bài:**

- PnP-H0: 5,4393 / 4,6695
- W1 với Depth Pro đầy đủ: 4,5726 / 1,9520
- W1 với cấu hình rút gọn: 4,8956 / 2,3796
- W1 với độ sâu hằng số: 8,2141 / 3,3717

Các số của Bảng 5 (ví dụ cấu hình đề xuất 5,25 m và PnP-H0 5,41 m trên 120 bộ ba; 3,64 m và 2,05 m trên 8 ảnh kiểm) được tính từ thư mục 120 bộ ba (`bo_120_bo_ba/`, kết quả đã lưu khớp Bảng 5) và 8 ảnh kiểm (ảnh và mốc có trong `data/`, mã chấm chưa kèm theo). Các tập lệnh `tinh_*.py` dùng cho Windows và cần các mô-đun của thư mục làm việc gốc nên chưa chạy lại được độc lập từ kho này; hãy đọc kết quả đã lưu. Riêng các số đo bằng độ sâu Pi 5 trên 15 ảnh (cấu hình đề xuất 4,44 / 3,92 m; 6 khối 10,23 / 4,66 m; PnP-H0 4,69 / 3,46 m) có trong `pi5_benchmark/ket_qua/phan_tich_pi.txt`.
Chạy chính Depth Pro cần trọng số tại `checkpoint/depth_pro.pt` và các thư viện trong `requirements-pi5.txt` (cần khoảng 6 GB RAM trống). Cấu hình đã đo `p24_late` (24 khối mảnh, 2 khối bộ mã hóa ảnh, nén token muộn, INT8) được chạy cùng bộ giải bằng `pi5_benchmark/do_pi.py`:

```bash
python pi5_benchmark/do_pi.py --thu --ban p24_late --backend fbgemm   # một ảnh, CPU x86
sh pi5_benchmark/do.sh --thu                                          # Raspberry Pi 5 (cần gói runtime của Pi)
```

Lưu ý: `app/main_v3.py --ultra-fast` là cấu hình 6 khối (`p6_early`), không phải `p24_late`. Lần chạy `do_pi.py` trên PC chưa được xác nhận trọn vẹn (máy thử còn quá ít RAM trống); các số đo Raspberry Pi 5 trong `pi5_benchmark/ket_qua/` được đo bằng chính script này.

Các bước đo trên Pi 5 nằm trong `pi5_benchmark/HUONG_DAN.md`.

## Hai bản `google_colab_v3.py`

- `app/google_colab_v3.py` (SHA-256 bắt đầu `4BE4E6E0FDA4`): bộ giải dùng cho kết quả định vị trong bài. Là tệp V7 Plus 2 gốc cộng thay đổi 7 dòng ở khởi tạo giai đoạn 2 của bộ giải (xem `docs/W1_PATCH.md`).
- `pi5_benchmark/google_colab_v3.py` (SHA-256 bắt đầu `1E2F5D105401`): tệp V7 Plus 2 gốc, đúng như dùng cho các lần đo thời gian trên Raspberry Pi 5 và các lần chạy lấy độ sâu trên Colab. Thay đổi nói trên chỉ ảnh hưởng bộ giải hình học, không ảnh hưởng mạng độ sâu, nên giá trị độ sâu và thời gian Depth Pro không đổi.

## Kết quả chính và giới hạn

**Hiệu quả.** Cấu hình rút gọn chạy trên Raspberry Pi 5 với trung vị 6,53 s mỗi ảnh (RAM đỉnh 2,83 GiB, khoảng 42 J mỗi ảnh). Mô hình đầy đủ 35 mảnh mất 190,4 s mỗi ảnh (đo trên hai ảnh).

**Định vị.** Độ sâu rút gọn chưa cho thấy cải thiện đáng tin cậy so với PnP-H0 không dùng độ sâu. Trên 8 ảnh kiểm, độ sâu hằng số cho kết quả tốt hơn.

Giới hạn:

- 120 bộ ba là tổ hợp từ 15 ảnh, không phải các phép thử độc lập, và một số lựa chọn mốc được điều chỉnh trong quá trình phát triển.
- Vị trí tham chiếu là ghim trên ảnh vệ tinh.
- Mọi ảnh được chụp từ các tầng nhà trong một khuôn viên đại học, không có ảnh drone.
- Trọng số Depth Pro không có trong kho này.

## Giấy phép

Chưa chọn. Mã Depth Pro trong `pi5_benchmark/ml-depth-pro/` và `third_party/ml-depth-pro/` lấy từ kho gốc và giữ giấy phép của kho đó.
