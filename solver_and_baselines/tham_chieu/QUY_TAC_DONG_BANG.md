# Quy tắc đóng băng cho test 1-4 (viết ngày 02/12/2026, TRƯỚC khi chạy)

Mục đích: **không phải chứng minh bộ giải của bài hơn P3P**. Mục đích là đo từng nguồn thông tin (độ cao đã biết, góc nghiêng, độ sâu) đóng góp bao nhiêu vào độ chính xác, và bộ giải còn đứng vững khi nhiễu không. Kết quả nào cũng được báo, kể cả bất lợi cho bộ giải.

Quy tắc chung:
- Không chỉnh tham số, quy tắc chọn nghiệm, lưới khởi tạo hay mức nhiễu sau khi xem kết quả. Nếu phát hiện lỗi mã: ghi vào `NHAT_KY_LOI.md` (lỗi gì, sửa thế nào, vì sao tin là lỗi), chạy lại TOÀN BỘ, giữ cả hai kết quả.
- Không dùng đáp án vị trí (GT) trong bất kỳ phương pháp nào. GT chỉ để tính sai số, gom cụm vị trí chụp và các cột đánh dấu "CHẨN ĐOÁN".
- Không sửa `W1_solver`, mã gốc, Word hay bất kỳ file ngoài thư mục `tmp\doi_chung_cung_tien_nghiem`.

## 1. Dữ liệu
Dùng lại đúng cách nạp dữ liệu của `bài báo\paper-workspace\output\phan_bien\bo_giai_test\04_chay_tat_ca\chay_tat_ca.py` (đọc kỹ phần `SETS`, `height`, `gtxy`, `ideal_z`). Bốn bộ:
- **S3**: Bảng 3 (theo ảnh, 3 mốc, 15 ảnh). Nguồn độ sâu: đầy đủ, p24_late, p6_early (đề xuất), hằng số, lý tưởng (chẩn đoán).
- **S2**: Bảng 2 (4-5 mốc, nhãn v2, 15 ảnh). Nguồn: p24_late, p6_early, hằng số, lý tưởng.
- **S4A**: Pi 26/11 "theo ảnh" (3 mốc, 15 ảnh). **S4B**: Pi 26/11 "tối ưu" (3 mốc, 15 ảnh). Nguồn: đề xuất (Pi), hằng số.
Độ cao: bản H2 (14,87 m cho IMG20261021165213, IMG20261021165232, IMG_3645, IMG_3646; các ảnh khác như trong dữ liệu). Độ cao d6 giữ như dữ liệu (chưa chốt, KHÔNG đổi).
Bộ giải của bài: `W1_solver\app\google_colab_v3.py` (đã vá A), gọi như `solve_camera_position_gauss_newton` trong `chay_tat_ca.py`.

## 2. Phương pháp (đóng băng)
Mọi phương pháp nhận cùng đầu vào: pixel mốc, ENU mốc (gồm độ cao mốc), tiêu cự, kích thước ảnh, độ cao camera H. Sai số = khoảng cách ngang (m) tới vị trí tham chiếu.

- **W1 (bộ giải của bài, W1_solver)** với mỗi nguồn độ sâu ở mục 1.
- **P3P-R**: OpenCV `solveP3P` (cờ `SOLVEP3P`; ghi thêm kết quả `AP3P` làm phụ). Dùng 3 mốc; nếu ảnh có 4-5 mốc thì chọn bộ 3 mốc có diện tích tam giác pixel lớn nhất. Quy tắc chọn nghiệm (cố định): (a) giữ nghiệm có cả 3 mốc ở phía trước camera (Cz>0); (b) giữ nghiệm camera "thẳng": trục "lên" của ảnh có thành phần Z thế giới > 0; (c) trong số còn lại chọn nghiệm có độ cao camera gần H nhất. Nếu không còn nghiệm nào: ghi "THẤT BẠI" (tính vào bảng, không bỏ ảnh). Ghi thêm số nghiệm sau từng bước lọc, và cột CHẨN ĐOÁN "nghiệm tốt nhất theo GT" (không dùng để xếp hạng).
- **PnP-H0**: cực tiểu sai số chiếu lại (pixel, bình phương nhỏ nhất, không robust), Z = H cố định, roll = 0, ẩn (x, y, yaw, pitch). Chạy cho mọi số mốc (3 trở lên).
- **PnP-Hr**: như PnP-H0 nhưng roll tự do với |roll| ≤ 0,35 rad (cùng giới hạn của bộ giải bài).
- **PnP-N** (chỉ S2, N ≥ 4): `cv2.solvePnP` với `SOLVEPNP_SQPNP`, không tiên nghiệm; áp dụng cùng bước lọc (a), (b); nếu không hợp lệ thì "THẤT BẠI".
Khởi tạo của PnP-H0 và PnP-Hr (lưới cố định, không GT): vị trí xy = trọng tâm mốc + k · span · (cos θ, sin θ), k ∈ {0,5; 1; 2; 4; 8}, θ gồm 24 hướng cách đều, span = khoảng cách xa nhất giữa hai mốc. Với mỗi điểm xuất phát, yaw khởi tạo sao cho trọng tâm mốc chiếu vào cột giữa ảnh, pitch khởi tạo từ H và khoảng cách ngang tới trọng tâm. Lấy nghiệm có sai số chiếu lại nhỏ nhất và mọi mốc ở phía trước camera. Mã chi tiết do người viết quyết định nhưng phải ghi đầy đủ trong README và không đổi sau khi xem kết quả.

## 3. Bốn test
**Test 1 (đối chứng cùng tiên nghiệm).** Chạy W1 (mọi nguồn), P3P-R, PnP-H0, PnP-Hr, và PnP-N trên S3, S2, S4A, S4B. Báo bảng: trung bình, trung vị, max, số ảnh ≤ 5 m, số THẤT BẠI.

**Test 2 (kiểm độc lập).** PnP-H0 phải tái lập số thăm dò của phiên trước: S4A ≈ 5,44 m và S4B ≈ 5,14 m (trung bình, H2) trong ±0,10 m. Nếu không tái lập: ghi "KHÔNG TÁI LẬP" và báo nguyên nhân khả dĩ, KHÔNG chỉnh cho khớp. P3P-R phải ra ≈ 22,00 m (S4A) và 3,15 m (S4B) trong ±0,10 m, cũng báo như vậy.

**Test 3 (nhiễu).** Với mỗi ảnh, mỗi mức, 30 mẫu, hạt giống cố định 20261202, nhiễu Gaussian độc lập:
- (a) pixel mốc σ ∈ {0, 2, 5, 10} px (mỗi tọa độ u, v);
- (b) GPS mốc σ = 1,5 m trên mỗi trục ENU ngang;
- (c) tiêu cự nhân với (1 + ε), ε ~ N(0, 0,03²);
- (d) kết hợp: pixel 5 px + GPS 1,5 m + tiêu cự 3%.
Giai đoạn 1 (bắt buộc): W1-hằng số, P3P-R, PnP-H0, PnP-Hr (S2 thêm PnP-N), trên cả bốn bộ. KHÔNG dùng W1 với độ sâu Depth Pro trong giai đoạn 1 (độ sâu giữ nguyên sẽ làm phép so không công bằng). Độ sâu lý tưởng không dùng ở test này.
Giai đoạn 2 (làm nếu khả thi, báo rõ nếu không): lấy lại độ sâu tại pixel bị nhiễu từ bản đồ độ sâu thật, cho p24_late và p6_early, để so W1-Depth Pro với W1-hằng số dưới nhiễu. Cần xuất bản đồ độ sâu từ lần chạy Depth Pro trên Colab; người viết đánh giá chi phí, nêu rõ chặn gì, không được bỏ giai đoạn 1 vì giai đoạn 2.
Báo: trung bình và trung vị theo mức nhiễu, tỉ lệ mẫu > 15 m.

**Test 4 (hình học).** Với mỗi ảnh tính: góc chắn lớn nhất và nhỏ nhất giữa các tia nhìn của mốc (độ); góc nhỏ nhất của tam giác mốc trên ảnh; tỷ lệ chân đế = khoảng cách ngang xa nhất giữa hai mốc / khoảng cách ngang trung bình từ camera tới mốc (dùng GT camera, đánh dấu CHẨN ĐOÁN); số nghiệm P3P hợp lệ ở từng bước lọc; cờ gần thẳng hàng (góc nhỏ nhất tam giác mốc < 5°). Chia mỗi bộ ảnh thành 3 nhóm theo tỷ lệ chân đế (thấp, giữa, cao) và báo sai số từng phương pháp theo nhóm, cùng độ chênh (hằng số - độ sâu) của W1. Chỉ mô tả, không thử giả thuyết (n nhỏ).

**Điều chỉnh ngày 02/12/2026, trước khi chạy Colab:** số mẫu nhiễu giảm từ 30 xuống **10** mỗi ảnh mỗi mức, vì ước lượng thời gian chạy Colab của 30 mẫu là 4-8 giờ (10 mẫu: khoảng 1-2,5 giờ). Chưa có kết quả nào của test 3 ngoài lần chạy thử cục bộ 3 mẫu để kiểm lỗi. Nếu 10 mẫu cho kết quả không rõ ràng, có thể chạy thêm 20 mẫu với cùng quy tắc và hạt giống khác (ghi rõ).

## 4. Thống kê
- So cặp theo ảnh (hiệu sai số), khoảng tin cậy 95% bằng bootstrap **theo cụm vị trí chụp**: gom các ảnh có vị trí tham chiếu cách nhau dưới 3 m thành một cụm, lấy mẫu lại cụm, 20000 lần, seed 0. Luôn báo số cụm.
- Cặp cần báo: W1-hằng số vs PnP-H0, vs PnP-Hr, vs P3P-R; W1-độ sâu vs W1-hằng số; PnP-H0 vs PnP-Hr.
- Không tuyên bố "có ý nghĩa" khi khoảng tin cậy chứa 0.

## 5. Sản phẩm
Mã trong `tmp\doi_chung_cung_tien_nghiem\ma\`; kết quả JSON và `bang_tong_hop.txt` (do `phan_tich.py` tạo từ kết quả JSON) trong `ket_qua\`; `README_CHAY.md` có đủ lệnh để người khác chạy lại từ đầu, kể cả đóng gói và chạy trên Google Colab (theo mẫu `phan_bien\ba_moc_colab\`: dong_goi.py, tai_len.py, cai_dat_tren_colab.py, chay_*.py). Colab CLI: `colab`, đặt `$env:PYTHONIOENCODING="utf-8"`. Python trên máy này: `py -3.9 -B`.
