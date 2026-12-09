# Mục 3 và 4 - số mốc và thành phần bộ giải

Dùng độ sâu đã lưu. Quy tắc khóa từ trước trong [QUY_TAC.md](QUY_TAC.md). Colab chạy CPU một luồng. [Kết quả từng ảnh và từng ca](KET_QUA.json).

## Cổng tái lập

| Tập | Đề xuất / hằng số (m) | Mốc đối chiếu (m) | Lệch lớn nhất từng ảnh so với số lưu (m) |
|---|---:|---:|---:|
| Bảng 2 | 3,742 / 3,583 | 3,742 / 3,583 | 0,0000000 |
| Bộ theo ảnh A | 4,552 / 8,225 | 4,550 / 8,220 | 0,0000024 |
| Bộ tối ưu B | 2,420 / 2,532 | 2,420 / 2,530 | 0,0000001 |

Đạt ngưỡng 0,01 m trên cả ba tập. Bản sao bật đủ hai thành phần tái lập nghiệm của mã gốc. Tập B đã chọn mốc bằng vị trí tham chiếu, chỉ dùng để mô tả.

## Mục 3 - Đổi số mốc trên cùng ảnh

| Tập và cách dùng mốc | Đề xuất TB | Hằng số TB | PnP-H0 TB | Đề xuất − hằng số, KTC 95% | Đề xuất − PnP-H0, KTC 95% |
|---|---:|---:|---:|---:|---:|
| Bảng 2 (15 ảnh), đủ 4–5 mốc | 3,74 | 3,58 | 5,71 | +0,16 m [−0,70; +1,07] | −1,97 m [−3,24; −0,71] |
| Bảng 2 (15 ảnh), 3 mốc, diện tích pixel lớn nhất | 5,30 | 5,22 | 6,11 | +0,08 m [−0,73; +0,87] | −0,81 m [−2,82; +1,60] |
| Bảng 2 (15 ảnh), mọi bộ ba, TB trong ảnh | 6,85 | 9,16 | 7,20 | −2,31 m [−3,64; −1,19] | −0,35 m [−2,23; +1,64] |
| Tập A, phần giao đủ dữ liệu (11 ảnh), đủ 4–5 mốc | 3,17 | 2,86 | 6,06 | +0,31 m [−0,45; +1,34] | −2,89 m [−4,17; −1,64] |
| Tập A, phần giao đủ dữ liệu (11 ảnh), 3 mốc, diện tích pixel lớn nhất | 5,44 | 5,11 | 6,77 | +0,33 m [−0,46; +1,24] | −1,33 m [−3,74; +1,98] |
| Tập A, phần giao đủ dữ liệu (11 ảnh), mọi bộ ba, TB trong ảnh | 5,69 | 6,81 | 7,70 | −1,12 m [−1,74; −0,53] | −2,01 m [−3,65; −0,52] |

- **Trên cùng 15 ảnh Bảng 2**, khi từ đủ mốc xuống ba mốc, hiệu đề xuất − hằng số thay đổi **−0,08 m [−0,90; +0,89]** với quy tắc diện tích lớn nhất (KTC theo ảnh chứa 0) và **−2,47 m [−3,93; −1,22]** khi lấy mọi bộ ba (KTC theo ảnh nằm dưới 0). Hiệu thay đổi âm nghĩa là đề xuất tương đối có lợi hơn so với hằng số.

- **Trên 11 ảnh đủ dữ liệu của tập A**, khi từ đủ mốc xuống ba mốc, hiệu đề xuất − hằng số thay đổi **+0,02 m [−1,11; +1,31]** với quy tắc diện tích lớn nhất (KTC theo ảnh chứa 0) và **−1,43 m [−2,69; −0,44]** khi lấy mọi bộ ba (KTC theo ảnh nằm dưới 0). Hiệu thay đổi âm nghĩa là đề xuất tương đối có lợi hơn so với hằng số.

- Trên Bảng 2, khi lấy mọi bộ ba, sai số tuyệt đối của cả đề xuất và hằng số đều tăng so với dùng đủ mốc. Hằng số tăng nhiều hơn. Mọi bộ ba được tính trung bình trong từng ảnh trước. Các phép chạy ba mốc dùng lại độ sâu đã lưu với đầu vào đầy đủ mốc, nên đối chiếu này đo ảnh hưởng của số mốc **ở bước giải hình học khi giữ độ sâu đầu vào**, chưa đo ảnh hưởng nếu suy luận Depth Pro lại cho từng bộ ba.
- Tập A, B có ba vị trí đặt máy. Trên phần lặp lại, 11 ảnh đều là cùng ảnh chụp đã dùng ở Bảng 2 và chỉ có D6 cùng D9-a. D9-b không đủ độ sâu đã lưu để lặp lại. Trong Bảng 2, ba ảnh D9 có một tọa độ tham chiếu lân cận D9-a, được ghi riêng trong bảng vị trí vì khác tọa độ lưu. Các nhóm này không bổ sung kiểm chứng độc lập.
- Ba quy tắc khám phá cho TB của đề xuất 3,74 m (góc trong nhỏ nhất lớn nhất), 4,89 m (cạnh ENU ngang ngắn nhất lớn nhất) và 6,49 m (diện tích ENU ngang lớn nhất) trên Bảng 2. Cần ảnh mới để kiểm chứng cách chọn mốc.
  - IMG_3645.HEIC: Không có vector 24 muộn và 6 sớm lưu đúng nội tại và điểm ảnh cho từ bốn mốc.
  - IMG_3646.HEIC: Không có vector 24 muộn và 6 sớm lưu đúng nội tại và điểm ảnh cho từ bốn mốc; d9_newest cùng ảnh chụp nhưng khác kích thước, tiêu cự và điểm ảnh.
  - IMG_3924.HEIC: Không có vector 24 muộn và 6 sớm lưu đúng nội tại và điểm ảnh cho từ bốn mốc.
  - IMG_3925.HEIC: Không có vector 24 muộn và 6 sớm lưu đúng nội tại và điểm ảnh cho từ bốn mốc.

## Mục 4 - Bật/tắt thành phần của bộ giải

Mỗi số dưới đây là hiệu sai số ngang TB của cấu hình 24 muộn so với khi bật cả hai. Dấu dương nghĩa là sai số tăng sau khi tắt. KTC theo ảnh mang tính mô tả.

| Tập | Tắt nửa mặt phẳng | Tắt năm vòng bổ sung | Tắt cả hai |
|---|---:|---:|---:|
| Bảng 2 | 0,00 m [0,00; 0,00] (0 ảnh dịch >1 m) | 0,00 m [0,00; 0,00] (0 ảnh dịch >1 m) | 0,00 m [0,00; 0,00] (0 ảnh dịch >1 m) |
| A, theo ảnh | +5,77 m [0,00; +14,42] (2 ảnh dịch >1 m) | +17,11 m [0,00; +34,32] (3 ảnh dịch >1 m) | +17,17 m [+2,89; +34,20] (4 ảnh dịch >1 m) |
| B, chọn bằng vị trí tham chiếu | +5,77 m [0,00; +14,42] (2 ảnh dịch >1 m) | 0,00 m [0,00; 0,00] (0 ảnh dịch >1 m) | +5,77 m [0,00; +14,42] (2 ảnh dịch >1 m) |

- **Đọc riêng từng thành phần với 24 muộn.**
  - Tắt nửa mặt phẳng. Bảng 2 trùng nghiệm trên 15/15 ảnh có cặp hợp lệ. A, theo ảnh: KTC theo ảnh chạm 0 ở độ chính xác hiển thị. B, chọn bằng vị trí tham chiếu: KTC theo ảnh chạm 0 ở độ chính xác hiển thị.
  - Tắt năm vòng bổ sung. Bảng 2 trùng nghiệm trên 15/15 ảnh có cặp hợp lệ. A, theo ảnh: KTC theo ảnh chạm 0 ở độ chính xác hiển thị. B, chọn bằng vị trí tham chiếu trùng nghiệm trên 15/15 ảnh có cặp hợp lệ.
- Hiệu ứng lớn tập trung ở một số ảnh. Khi tắt nửa mặt phẳng với 24 muộn, IMG_3924 và IMG_3925 ở cùng D9-b tăng từ 1,27/0,27 m lên 44,64/43,43 m, xuất hiện ở cả A và B. Khi tắt năm vòng trên A, d6 (4), (6), (9) tăng từ 2,87/0,99/0,99 m lên 87,55/87,29/86,62 m. Trên Bảng 2, cả bốn nguồn giữ nghiệm trong ngưỡng 10⁻⁶ m cho mọi cặp có dữ liệu. Bảng chi tiết liệt kê từng ảnh và mọi tổ hợp. Depth Pro đầy đủ có dữ liệu đúng ảnh và nội tại ở 11/15 ảnh Bảng 2. Thiếu trên d9_8k_fullhd, d9_newest, d9_tang_3 và d9_xa_2. Kết quả đầy đủ ở Bảng 2 chỉ tính trên 11 ảnh có độ sâu.
- Cờ nửa mặt phẳng điều khiển lọc điểm khởi tạo, giảm bước và điều kiện ưu tiên nghiệm ở cả đường chính và nhánh bỏ một mốc. Mã kiểm tra tại [dòng 2994](bo_giai_bat_tat.py#L2994), [3126](bo_giai_bat_tat.py#L3126), [3135](bo_giai_bat_tat.py#L3135), [3506](bo_giai_bat_tat.py#L3506), [3641](bo_giai_bat_tat.py#L3641), [3653](bo_giai_bat_tat.py#L3653). Năm vòng bổ sung được điều khiển tại [dòng 2992](bo_giai_bat_tat.py#L2992) và [3501](bo_giai_bat_tat.py#L3501).

## Điểm chấm và giới hạn

- Người dùng cho biết 15 ảnh đã được agent chấm lại và người dùng kiểm. Dấu vết trong QUY_TAC của nhãn xanh và KET_QUA.json.doi_diem xác nhận đợt xanh đổi điểm ở bảy ảnh D6. Bảng 2 dùng đợt xanh cho bảy ảnh đó và nhãn v2 cho tám ảnh còn lại. Hồ sơ hiện có không ghi một bộ điểm mới riêng cho cả 15 ảnh.
- Số liệu đến từ tập phát triển và ít vị trí. Các khoảng theo ảnh không chứng minh khả năng tổng quát hóa. Tập B chọn mốc bằng vị trí tham chiếu. Cấu hình đề xuất vẫn dùng đúng ba mốc.

## Có nên đưa vào bài

Chỉ là bản nháp, chưa chèn.

### Mục 3

Nên cân nhắc một bảng gồm ba chế độ số mốc trên cùng 15 ảnh Bảng 2, báo TB của đề xuất và hằng số, hiệu theo cặp và KTC của thay đổi. Các quy tắc khám phá có thể để ở phụ lục.

“Trên cùng 15 ảnh, hiệu sai số giữa cấu hình đề xuất và độ sâu hằng số thay đổi −0,08 m khi chọn tam giác pixel lớn nhất (KTC 95% [−0,90; +0,89]) và −2,47 m khi tính trên mọi bộ ba (KTC 95% [−3,93; −1,22]). Khi dùng mọi bộ ba, sai số tuyệt đối tăng ở cả hai nguồn. Phép thử giữ độ sâu đã lưu và chỉ đổi tập mốc của bộ giải.”

### Mục 4

Cân nhắc một bảng 2 × 2 cho cấu hình 24 muộn trên bộ A, kèm số ảnh có nghiệm dịch >1 m. Hai tập còn lại và các nguồn độ sâu khác giúp kiểm phạm vi kết luận, có thể để ở phụ lục.

“Với bộ mốc theo ảnh và cấu hình 24 muộn, tắt nửa mặt phẳng làm nghiệm dịch hơn 1 m trên hai ảnh ở D9-b. Tắt các vòng bổ sung làm nghiệm dịch hơn 1 m trên ba ảnh ở D6. Các ca này làm tăng sai số trung bình của tập, và dữ liệu hiện có chưa cho biết mức ảnh hưởng ở vị trí mới.”

## Câu trong bài hiện tại cần rà khi bổ sung

- Mục 4.3, câu “Một cách giải thích có thể là các ràng buộc hình học đã chi phối bài toán khi có nhiều mốc, nhưng bài báo chưa có thí nghiệm riêng để khẳng định điều này.” Nếu đưa mục 3 vào, thay bằng kết quả hiệu theo cặp trên cùng ảnh, giới hạn ở độ sâu đã lưu; thí nghiệm chưa cô lập cơ chế hình học bên trong.
- Mục 5, câu “đóng góp riêng của [ràng buộc nửa mặt phẳng] chưa được đánh giá bằng thực nghiệm” và mục hạn chế có câu tương tự. Khi đưa mục 4 vào, cập nhật bằng kết quả tắt riêng, nêu số ảnh đổi nghiệm và KTC theo ảnh.
- Mục 4.4 phần hạn chế mô tả vai trò của năm vòng bổ sung. Cập nhật theo kết quả tắt vòng, nêu rõ tập và cấu hình có thay đổi. Các số trong Bảng 2–6 và Hình 5–7 thuộc giao thức hiện tại.

## Bảng chi tiết

<details><summary>Mục 3: thống kê đầy đủ, bộ ba khám phá và vị trí</summary>

### Mục 3 — tập Bảng 2

#### Kết quả chính

| Cấu hình | Nguồn | Ảnh n | Có nghiệm | TB (m) | TV (m) | P90 (m) | Max (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Đủ 4–5 mốc | 24 khối nén muộn | 15 | 15 | 3,74 | 3,01 | 6,31 | 6,94 | 11 | 0 | 0 | 0 |
| Đủ 4–5 mốc | 6 khối nén sớm | 15 | 15 | 3,75 | 3,02 | 6,71 | 8,58 | 12 | 0 | 0 | 0 |
| Đủ 4–5 mốc | Độ sâu hằng | 15 | 15 | 3,58 | 2,86 | 5,67 | 9,27 | 13 | 0 | 0 | 0 |
| Đủ 4–5 mốc | Độ sâu lý tưởng | 15 | 15 | 3,60 | 2,82 | 6,22 | 7,60 | 12 | 0 | 0 | 0 |
| Đủ 4–5 mốc | PnP-H0 | 15 | 15 | 5,71 | 4,92 | 8,29 | 12,76 | 8 | 0 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | 24 khối nén muộn | 15 | 15 | 5,30 | 3,78 | 6,74 | 26,65 | 12 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | 6 khối nén sớm | 15 | 15 | 5,09 | 3,60 | 6,33 | 25,42 | 12 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | Độ sâu hằng | 15 | 15 | 5,22 | 3,64 | 7,56 | 25,15 | 12 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | Độ sâu lý tưởng | 15 | 15 | 5,50 | 3,39 | 9,37 | 26,47 | 11 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | PnP-H0 | 15 | 15 | 6,11 | 4,73 | 10,65 | 14,11 | 8 | 0 | 0 | 0 |
| Mọi bộ ba | 24 khối nén muộn | 15 | 15 | 6,85 | 6,45 | 12,41 | 14,06 | 6 | 0 | 0 | 0 |
| Mọi bộ ba | 6 khối nén sớm | 15 | 15 | 9,30 | 7,98 | 16,97 | 21,45 | 3 | 1 | 0 | 0 |
| Mọi bộ ba | Độ sâu hằng | 15 | 15 | 9,16 | 7,77 | 17,11 | 22,52 | 3 | 1 | 0 | 0 |
| Mọi bộ ba | Độ sâu lý tưởng | 15 | 15 | 5,04 | 4,16 | 6,60 | 12,88 | 8 | 0 | 0 | 0 |
| Mọi bộ ba | PnP-H0 | 15 | 15 | 7,20 | 6,34 | 11,36 | 13,52 | 4 | 0 | 0 | 0 |

#### Số liệu thô trên mọi bộ ba

| Nguồn | Bộ ba n | Có nghiệm | TB ca (m) | TV ca (m) | P90 ca (m) | Max ca (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 khối nén muộn | 126 | 126 | 7,11 | 5,25 | 12,00 | 40,68 | 62 | 7 | 0 | 0 |
| 6 khối nén sớm | 126 | 126 | 9,37 | 5,14 | 20,56 | 81,15 | 62 | 13 | 0 | 0 |
| Độ sâu hằng | 126 | 126 | 9,24 | 4,57 | 19,12 | 81,87 | 66 | 12 | 0 | 0 |
| Độ sâu lý tưởng | 126 | 126 | 5,10 | 3,35 | 9,92 | 28,55 | 81 | 3 | 0 | 0 |
| PnP-H0 | 126 | 126 | 7,23 | 6,16 | 13,16 | 19,13 | 50 | 0 | 0 | 0 |

Số liệu chính của chế độ mọi bộ ba lấy trung bình sai số trong từng ảnh trước, sau đó cho mỗi ảnh một trọng số bằng nhau.

#### Hiệu theo cặp

| Chế độ | Hiệu theo cặp | n ảnh chung | Trung bình (m) | KTC 95% bootstrap theo ảnh |
|---|---|---:|---:|---:|
| Đủ 4–5 mốc | 24 muộn − độ sâu hằng | 15 | 0,16 | [-0,70; 1,07] |
| Đủ 4–5 mốc | 24 muộn − PnP-H0 | 15 | -1,97 | [-3,24; -0,71] |
| Ba mốc, diện tích pixel lớn nhất | 24 muộn − độ sâu hằng | 15 | 0,08 | [-0,73; 0,87] |
| Ba mốc, diện tích pixel lớn nhất | 24 muộn − PnP-H0 | 15 | -0,81 | [-2,82; 1,60] |
| Mọi bộ ba | 24 muộn − độ sâu hằng | 15 | -2,31 | [-3,64; -1,19] |
| Mọi bộ ba | 24 muộn − PnP-H0 | 15 | -0,35 | [-2,23; 1,64] |

#### Ba quy tắc chọn mốc khám phá

| Quy tắc khám phá | Nguồn | Ảnh n | Có nghiệm | TB (m) | TV (m) | P90 (m) | Max (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Góc trong nhỏ nhất lớn nhất | 24 khối nén muộn | 15 | 15 | 3,74 | 3,16 | 6,00 | 15,83 | 13 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | 6 khối nén sớm | 15 | 15 | 5,50 | 3,46 | 13,57 | 18,22 | 11 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | Độ sâu hằng | 15 | 15 | 5,53 | 3,37 | 12,53 | 18,14 | 11 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | Độ sâu lý tưởng | 15 | 15 | 4,75 | 3,39 | 9,10 | 15,20 | 10 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | PnP-H0 | 15 | 15 | 5,95 | 3,76 | 13,38 | 19,10 | 10 | 0 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | 24 khối nén muộn | 15 | 15 | 4,89 | 3,64 | 6,00 | 26,65 | 13 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | 6 khối nén sớm | 15 | 15 | 4,85 | 3,36 | 6,33 | 25,42 | 12 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | Độ sâu hằng | 15 | 15 | 5,02 | 3,64 | 7,56 | 25,15 | 12 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | Độ sâu lý tưởng | 15 | 15 | 4,74 | 3,35 | 6,59 | 26,47 | 12 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | PnP-H0 | 15 | 15 | 6,12 | 5,31 | 9,33 | 14,11 | 6 | 0 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | 24 khối nén muộn | 15 | 15 | 6,49 | 3,88 | 11,60 | 26,65 | 9 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | 6 khối nén sớm | 15 | 15 | 5,29 | 3,62 | 6,65 | 25,42 | 11 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | Độ sâu hằng | 15 | 15 | 5,18 | 3,80 | 6,62 | 25,15 | 12 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | Độ sâu lý tưởng | 15 | 15 | 6,98 | 3,39 | 13,80 | 26,47 | 9 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | PnP-H0 | 15 | 15 | 6,33 | 5,24 | 10,65 | 14,11 | 7 | 0 | 0 | 0 |

Các quy tắc khám phá chỉ được xác nhận trên ảnh mới.

Hiệu theo cặp cho từng quy tắc:

| Chế độ | Hiệu theo cặp | n ảnh chung | Trung bình (m) | KTC 95% bootstrap theo ảnh |
|---|---|---:|---:|---:|
| Góc trong nhỏ nhất lớn nhất | 24 muộn − độ sâu hằng | 15 | -1,79 | [-3,91; -0,41] |
| Góc trong nhỏ nhất lớn nhất | 24 muộn − PnP-H0 | 15 | -2,21 | [-4,93; -0,31] |
| Cạnh ENU ngang ngắn nhất lớn nhất | 24 muộn − độ sâu hằng | 15 | -0,13 | [-0,79; 0,44] |
| Cạnh ENU ngang ngắn nhất lớn nhất | 24 muộn − PnP-H0 | 15 | -1,23 | [-3,33; 1,31] |
| Diện tích ENU ngang lớn nhất | 24 muộn − độ sâu hằng | 15 | 1,31 | [-0,05; 2,87] |
| Diện tích ENU ngang lớn nhất | 24 muộn − PnP-H0 | 15 | 0,16 | [-2,40; 2,96] |

#### Thay đổi lợi ích khi giảm số mốc

| Chuyển từ đủ mốc sang | n ảnh chung | Thay đổi của (24 muộn − hằng), m | KTC 95% bootstrap theo ảnh |
|---|---:|---:|---:|
| Ba mốc diện tích pixel lớn nhất | 15 | -0,08 | [-0,90; 0,89] |
| Mọi bộ ba, trung bình từng ảnh | 15 | -2,47 | [-3,93; -1,22] |

Thay đổi được tính bằng hiệu (24 muộn − hằng) ở chế độ ba mốc trừ hiệu cùng cặp ở chế độ đủ mốc. Khoảng tin cậy bootstrap theo ảnh chỉ mô tả tập hiện có; ảnh từ cùng vị trí không độc lập.

#### Chênh lệch theo vị trí đặt máy

| Vị trí | Ảnh n | Đủ mốc: 24 muộn−hằng | Đủ mốc: 24 muộn−PnP | Diện tích pixel: 24 muộn−hằng | Diện tích pixel: 24 muộn−PnP | Mọi bộ ba: 24 muộn−hằng | Mọi bộ ba: 24 muộn−PnP | Đổi gap hằng: diện tích / mọi bộ ba (m) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0,28 | -2,72 | 0,44 | -0,62 | -1,09 | -1,96 | 0,15 / -1,37 |
| D9-a | 3 | 0,38 | -3,03 | -0,14 | -3,53 | -1,83 | -0,83 | -0,53 / -2,21 |
| tham chiếu 21.003883/105.843750 | 3 | -0,44 | 1,36 | -0,77 | 1,37 | -6,46 | 4,96 | -0,34 / -6,02 |

Bootstrap theo ảnh không làm tăng số vị trí độc lập.

### Mục 3 — lặp lại trên tập ba mốc A

Phân tích lặp lại chỉ gồm ảnh đủ điều kiện và có độ sâu khớp đúng điểm mốc. Ảnh trùng với Bảng 2 là phơi cảnh dùng chung, không phải kiểm chứng độc lập.

#### Kết quả chính

| Cấu hình | Nguồn | Ảnh n | Có nghiệm | TB (m) | TV (m) | P90 (m) | Max (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Đủ 4–5 mốc | 24 khối nén muộn | 11 | 11 | 3,17 | 2,93 | 4,68 | 6,90 | 10 | 0 | 0 | 0 |
| Đủ 4–5 mốc | 6 khối nén sớm | 11 | 11 | 3,30 | 2,59 | 4,42 | 8,58 | 10 | 0 | 0 | 0 |
| Đủ 4–5 mốc | Độ sâu hằng | 11 | 11 | 2,86 | 2,71 | 4,10 | 4,33 | 11 | 0 | 0 | 0 |
| Đủ 4–5 mốc | Độ sâu lý tưởng | 11 | 11 | 2,92 | 2,64 | 3,79 | 5,35 | 10 | 0 | 0 | 0 |
| Đủ 4–5 mốc | PnP-H0 | 11 | 11 | 6,06 | 4,92 | 8,36 | 12,76 | 6 | 0 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | 24 khối nén muộn | 11 | 11 | 5,44 | 3,19 | 6,40 | 26,65 | 9 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | 6 khối nén sớm | 11 | 11 | 5,18 | 3,23 | 4,77 | 25,42 | 10 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | Độ sâu hằng | 11 | 11 | 5,11 | 3,21 | 4,99 | 25,15 | 10 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | Độ sâu lý tưởng | 11 | 11 | 5,68 | 2,99 | 11,06 | 26,47 | 9 | 1 | 0 | 0 |
| Ba mốc, diện tích pixel lớn nhất | PnP-H0 | 11 | 11 | 6,77 | 5,88 | 11,12 | 14,11 | 5 | 0 | 0 | 0 |
| Mọi bộ ba | 24 khối nén muộn | 11 | 11 | 5,69 | 4,88 | 8,80 | 13,22 | 6 | 0 | 0 | 0 |
| Mọi bộ ba | 6 khối nén sớm | 11 | 11 | 7,10 | 7,79 | 9,04 | 15,22 | 3 | 0 | 0 | 0 |
| Mọi bộ ba | Độ sâu hằng | 11 | 11 | 6,81 | 7,09 | 8,89 | 15,19 | 3 | 0 | 0 | 0 |
| Mọi bộ ba | Độ sâu lý tưởng | 11 | 11 | 4,93 | 4,07 | 5,30 | 12,88 | 7 | 0 | 0 | 0 |
| Mọi bộ ba | PnP-H0 | 11 | 11 | 7,70 | 7,89 | 12,52 | 13,52 | 4 | 0 | 0 | 0 |

#### Số liệu thô trên mọi bộ ba

| Nguồn | Bộ ba n | Có nghiệm | TB ca (m) | TV ca (m) | P90 ca (m) | Max ca (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 khối nén muộn | 92 | 92 | 6,30 | 4,68 | 10,93 | 40,68 | 49 | 3 | 0 | 0 |
| 6 khối nén sớm | 92 | 92 | 7,56 | 4,66 | 18,19 | 28,81 | 49 | 7 | 0 | 0 |
| Độ sâu hằng | 92 | 92 | 7,34 | 4,20 | 18,11 | 28,78 | 54 | 6 | 0 | 0 |
| Độ sâu lý tưởng | 92 | 92 | 5,09 | 3,25 | 10,17 | 26,47 | 61 | 2 | 0 | 0 |
| PnP-H0 | 92 | 92 | 7,78 | 7,18 | 14,03 | 19,13 | 30 | 0 | 0 | 0 |

Số liệu chính của chế độ mọi bộ ba lấy trung bình sai số trong từng ảnh trước, sau đó cho mỗi ảnh một trọng số bằng nhau.

#### Hiệu theo cặp

| Chế độ | Hiệu theo cặp | n ảnh chung | Trung bình (m) | KTC 95% bootstrap theo ảnh |
|---|---|---:|---:|---:|
| Đủ 4–5 mốc | 24 muộn − độ sâu hằng | 11 | 0,31 | [-0,45; 1,34] |
| Đủ 4–5 mốc | 24 muộn − PnP-H0 | 11 | -2,89 | [-4,17; -1,64] |
| Ba mốc, diện tích pixel lớn nhất | 24 muộn − độ sâu hằng | 11 | 0,33 | [-0,46; 1,24] |
| Ba mốc, diện tích pixel lớn nhất | 24 muộn − PnP-H0 | 11 | -1,33 | [-3,74; 1,98] |
| Mọi bộ ba | 24 muộn − độ sâu hằng | 11 | -1,12 | [-1,74; -0,53] |
| Mọi bộ ba | 24 muộn − PnP-H0 | 11 | -2,01 | [-3,65; -0,52] |

#### Ba quy tắc chọn mốc khám phá

| Quy tắc khám phá | Nguồn | Ảnh n | Có nghiệm | TB (m) | TV (m) | P90 (m) | Max (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Góc trong nhỏ nhất lớn nhất | 24 khối nén muộn | 11 | 11 | 3,32 | 1,84 | 3,88 | 15,83 | 10 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | 6 khối nén sớm | 11 | 11 | 5,75 | 3,23 | 17,93 | 18,22 | 9 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | Độ sâu hằng | 11 | 11 | 5,53 | 3,21 | 15,62 | 18,14 | 9 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | Độ sâu lý tưởng | 11 | 11 | 4,66 | 3,35 | 9,62 | 15,20 | 8 | 0 | 0 | 0 |
| Góc trong nhỏ nhất lớn nhất | PnP-H0 | 11 | 11 | 6,55 | 3,26 | 16,69 | 19,10 | 7 | 0 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | 24 khối nén muộn | 11 | 11 | 4,88 | 3,16 | 3,88 | 26,65 | 10 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | 6 khối nén sớm | 11 | 11 | 4,86 | 2,77 | 4,77 | 25,42 | 10 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | Độ sâu hằng | 11 | 11 | 4,84 | 3,21 | 4,99 | 25,15 | 10 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | Độ sâu lý tưởng | 11 | 11 | 4,64 | 2,75 | 3,53 | 26,47 | 10 | 1 | 0 | 0 |
| Cạnh ENU ngang ngắn nhất lớn nhất | PnP-H0 | 11 | 11 | 6,79 | 5,88 | 9,94 | 14,11 | 3 | 0 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | 24 khối nén muộn | 11 | 11 | 7,01 | 3,82 | 12,16 | 26,65 | 7 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | 6 khối nén sớm | 11 | 11 | 5,38 | 3,60 | 5,57 | 25,42 | 9 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | Độ sâu hằng | 11 | 11 | 5,22 | 3,64 | 4,99 | 25,15 | 10 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | Độ sâu lý tưởng | 11 | 11 | 7,59 | 3,35 | 13,89 | 26,47 | 7 | 1 | 0 | 0 |
| Diện tích ENU ngang lớn nhất | PnP-H0 | 11 | 11 | 7,02 | 5,88 | 11,12 | 14,11 | 4 | 0 | 0 | 0 |

Các quy tắc khám phá chỉ được xác nhận trên ảnh mới.

Hiệu theo cặp cho từng quy tắc:

| Chế độ | Hiệu theo cặp | n ảnh chung | Trung bình (m) | KTC 95% bootstrap theo ảnh |
|---|---|---:|---:|---:|
| Góc trong nhỏ nhất lớn nhất | 24 muộn − độ sâu hằng | 11 | -2,21 | [-4,96; -0,57] |
| Góc trong nhỏ nhất lớn nhất | 24 muộn − PnP-H0 | 11 | -3,24 | [-6,62; -0,94] |
| Cạnh ENU ngang ngắn nhất lớn nhất | 24 muộn − độ sâu hằng | 11 | 0,04 | [-0,53; 0,59] |
| Cạnh ENU ngang ngắn nhất lớn nhất | 24 muộn − PnP-H0 | 11 | -1,90 | [-4,44; 1,57] |
| Diện tích ENU ngang lớn nhất | 24 muộn − độ sâu hằng | 11 | 1,78 | [0,05; 3,84] |
| Diện tích ENU ngang lớn nhất | 24 muộn − PnP-H0 | 11 | -0,01 | [-3,34; 3,90] |

#### Thay đổi lợi ích khi giảm số mốc

| Chuyển từ đủ mốc sang | n ảnh chung | Thay đổi của (24 muộn − hằng), m | KTC 95% bootstrap theo ảnh |
|---|---:|---:|---:|
| Ba mốc diện tích pixel lớn nhất | 11 | 0,02 | [-1,11; 1,31] |
| Mọi bộ ba, trung bình từng ảnh | 11 | -1,43 | [-2,69; -0,44] |

Thay đổi được tính bằng hiệu (24 muộn − hằng) ở chế độ ba mốc trừ hiệu cùng cặp ở chế độ đủ mốc. Khoảng tin cậy bootstrap theo ảnh chỉ mô tả tập hiện có; ảnh từ cùng vị trí không độc lập.

#### Chênh lệch theo vị trí đặt máy

| Vị trí | Ảnh n | Đủ mốc: 24 muộn−hằng | Đủ mốc: 24 muộn−PnP | Diện tích pixel: 24 muộn−hằng | Diện tích pixel: 24 muộn−PnP | Mọi bộ ba: 24 muộn−hằng | Mọi bộ ba: 24 muộn−PnP | Đổi gap hằng: diện tích / mọi bộ ba (m) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D6 | 9 | 0,28 | -2,72 | 0,44 | -0,62 | -1,09 | -1,96 | 0,15 / -1,37 |
| D9-a | 2 | 0,44 | -3,61 | -0,14 | -4,50 | -1,25 | -2,21 | -0,58 / -1,69 |

Bootstrap theo ảnh không làm tăng số vị trí độc lập.

</details>

<details><summary>Mục 4: mọi tổ hợp và từng ảnh có nghiệm dịch trên 1 m</summary>

## Mục 4 – Bật/tắt thành phần

Các tổ hợp cờ được ghi theo thứ tự nửa mặt phẳng/vòng khởi tạo bổ sung. Cột số liệu ghi n yêu cầu (đạt/thiếu dữ liệu/không nghiệm); sai số theo thứ tự trung bình, trung vị, P90 và cực đại (m). ΔTB là chênh lệch tổ hợp đang xét − cả hai bật (11), kèm khoảng tin cậy 95%; “trùng” là số nghiệm không dịch quá 10⁻⁶ m.

| Tập | Nguồn độ sâu | HP/vòng | n (đạt/thiếu/lỗi) | TB / TV / P90 / Max (m) | >20 m | Dịch >1 m | Δn; ΔTB [KTC 95%] | Trùng |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Bảng 2 | 24 khối, nén muộn | 11 (bật/bật) | 15 (15/0/0) | 3,74 / 3,01 / 6,31 / 6,94 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | 24 khối, nén muộn | 01 (tắt/bật) | 15 (15/0/0) | 3,74 / 3,01 / 6,31 / 6,94 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | 24 khối, nén muộn | 10 (bật/tắt) | 15 (15/0/0) | 3,74 / 3,01 / 6,31 / 6,94 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | 24 khối, nén muộn | 00 (tắt/tắt) | 15 (15/0/0) | 3,74 / 3,01 / 6,31 / 6,94 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | Depth Pro đầy đủ | 11 (bật/bật) | 15 (11/4/0) | 3,51 / 3,33 / 5,05 / 5,28 | 0 | 0 | 11; 0,00 [0,00; 0,00] | 11 |
| Bảng 2 | Depth Pro đầy đủ | 01 (tắt/bật) | 15 (11/4/0) | 3,51 / 3,33 / 5,05 / 5,28 | 0 | 0 | 11; 0,00 [0,00; 0,00] | 11 |
| Bảng 2 | Depth Pro đầy đủ | 10 (bật/tắt) | 15 (11/4/0) | 3,51 / 3,33 / 5,05 / 5,28 | 0 | 0 | 11; 0,00 [0,00; 0,00] | 11 |
| Bảng 2 | Depth Pro đầy đủ | 00 (tắt/tắt) | 15 (11/4/0) | 3,51 / 3,33 / 5,05 / 5,28 | 0 | 0 | 11; 0,00 [0,00; 0,00] | 11 |
| Bảng 2 | 6 khối, nén sớm | 11 (bật/bật) | 15 (15/0/0) | 3,75 / 3,02 / 6,71 / 8,58 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | 6 khối, nén sớm | 01 (tắt/bật) | 15 (15/0/0) | 3,75 / 3,02 / 6,71 / 8,58 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | 6 khối, nén sớm | 10 (bật/tắt) | 15 (15/0/0) | 3,75 / 3,02 / 6,71 / 8,58 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | 6 khối, nén sớm | 00 (tắt/tắt) | 15 (15/0/0) | 3,75 / 3,02 / 6,71 / 8,58 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | Độ sâu hằng số | 11 (bật/bật) | 15 (15/0/0) | 3,58 / 2,86 / 5,67 / 9,27 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | Độ sâu hằng số | 01 (tắt/bật) | 15 (15/0/0) | 3,58 / 2,86 / 5,67 / 9,27 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | Độ sâu hằng số | 10 (bật/tắt) | 15 (15/0/0) | 3,58 / 2,86 / 5,67 / 9,27 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| Bảng 2 | Độ sâu hằng số | 00 (tắt/tắt) | 15 (15/0/0) | 3,58 / 2,86 / 5,67 / 9,27 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| A | 24 khối, nén muộn | 11 (bật/bật) | 15 (15/0/0) | 4,55 / 2,66 / 10,38 / 17,73 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| A | 24 khối, nén muộn | 01 (tắt/bật) | 15 (15/0/0) | 10,32 / 2,99 / 33,15 / 44,64 | 2 | 2 | 15; +5,77 [0,00; +14,42] | 13 |
| A | 24 khối, nén muộn | 10 (bật/tắt) | 15 (15/0/0) | 21,66 / 3,70 / 87,02 / 87,55 | 3 | 3 | 15; +17,11 [0,00; +34,32] | 12 |
| A | 24 khối, nén muộn | 00 (tắt/tắt) | 15 (15/0/0) | 21,72 / 9,44 / 70,23 / 87,55 | 4 | 4 | 15; +17,17 [+2,89; +34,20] | 11 |
| A | Depth Pro đầy đủ | 11 (bật/bật) | 15 (15/0/0) | 4,71 / 2,56 / 10,50 / 15,16 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| A | Depth Pro đầy đủ | 01 (tắt/bật) | 15 (15/0/0) | 10,51 / 3,43 / 32,35 / 43,86 | 2 | 2 | 15; +5,81 [0,00; +14,52] | 13 |
| A | Depth Pro đầy đủ | 10 (bật/tắt) | 15 (15/0/0) | 4,71 / 2,56 / 10,50 / 15,16 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| A | Depth Pro đầy đủ | 00 (tắt/tắt) | 15 (15/0/0) | 10,51 / 3,43 / 32,35 / 43,86 | 2 | 2 | 15; +5,81 [0,00; +14,52] | 13 |
| A | 6 khối, nén sớm | 11 (bật/bật) | 15 (15/0/0) | 8,55 / 3,13 / 20,58 / 26,22 | 2 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| A | 6 khối, nén sớm | 01 (tắt/bật) | 15 (15/0/0) | 14,27 / 3,45 / 37,95 / 46,27 | 4 | 2 | 15; +5,72 [0,00; +14,30] | 13 |
| A | 6 khối, nén sớm | 10 (bật/tắt) | 15 (15/0/0) | 8,55 / 3,13 / 20,58 / 26,22 | 2 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| A | 6 khối, nén sớm | 00 (tắt/tắt) | 15 (15/0/0) | 14,27 / 3,45 / 37,95 / 46,27 | 4 | 2 | 15; +5,72 [0,00; +14,30] | 13 |
| A | Độ sâu hằng số | 11 (bật/bật) | 15 (15/0/0) | 8,22 / 3,10 / 19,15 / 26,15 | 1 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| A | Độ sâu hằng số | 01 (tắt/bật) | 15 (15/0/0) | 13,94 / 3,37 / 37,94 / 46,23 | 3 | 2 | 15; +5,72 [0,00; +14,30] | 13 |
| A | Độ sâu hằng số | 10 (bật/tắt) | 15 (15/0/0) | 8,22 / 3,10 / 19,15 / 26,15 | 1 | 0 | 15; 0,00 [0,00; 0,00] | 14 |
| A | Độ sâu hằng số | 00 (tắt/tắt) | 15 (15/0/0) | 13,94 / 3,37 / 37,94 / 46,23 | 3 | 2 | 15; +5,72 [0,00; +14,30] | 12 |
| B | 24 khối, nén muộn | 11 (bật/bật) | 15 (15/0/0) | 2,42 / 1,89 / 3,90 / 6,82 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | 24 khối, nén muộn | 01 (tắt/bật) | 15 (15/0/0) | 8,19 / 2,66 / 28,79 / 44,64 | 2 | 2 | 15; +5,77 [0,00; +14,42] | 13 |
| B | 24 khối, nén muộn | 10 (bật/tắt) | 15 (15/0/0) | 2,42 / 1,89 / 3,90 / 6,82 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | 24 khối, nén muộn | 00 (tắt/tắt) | 15 (15/0/0) | 8,19 / 2,66 / 28,79 / 44,64 | 2 | 2 | 15; +5,77 [0,00; +14,42] | 13 |
| B | Depth Pro đầy đủ | 11 (bật/bật) | 15 (15/0/0) | 2,77 / 2,60 / 4,81 / 5,75 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | Depth Pro đầy đủ | 01 (tắt/bật) | 15 (15/0/0) | 8,57 / 3,40 / 28,59 / 43,86 | 2 | 2 | 15; +5,81 [0,00; +14,52] | 13 |
| B | Depth Pro đầy đủ | 10 (bật/tắt) | 15 (15/0/0) | 2,77 / 2,60 / 4,81 / 5,75 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | Depth Pro đầy đủ | 00 (tắt/tắt) | 15 (15/0/0) | 8,57 / 3,40 / 28,59 / 43,86 | 2 | 2 | 15; +5,81 [0,00; +14,52] | 13 |
| B | 6 khối, nén sớm | 11 (bật/bật) | 15 (15/0/0) | 2,54 / 2,76 / 3,57 / 3,96 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | 6 khối, nén sớm | 01 (tắt/bật) | 15 (15/0/0) | 8,26 / 2,79 / 29,05 / 46,27 | 2 | 2 | 15; +5,72 [0,00; +14,30] | 13 |
| B | 6 khối, nén sớm | 10 (bật/tắt) | 15 (15/0/0) | 2,54 / 2,76 / 3,57 / 3,96 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | 6 khối, nén sớm | 00 (tắt/tắt) | 15 (15/0/0) | 8,26 / 2,79 / 29,05 / 46,27 | 2 | 2 | 15; +5,72 [0,00; +14,30] | 13 |
| B | Độ sâu hằng số | 11 (bật/bật) | 15 (15/0/0) | 2,53 / 2,61 / 3,77 / 4,01 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | Độ sâu hằng số | 01 (tắt/bật) | 15 (15/0/0) | 8,25 / 2,61 / 29,08 / 46,23 | 2 | 2 | 15; +5,72 [0,00; +14,30] | 13 |
| B | Độ sâu hằng số | 10 (bật/tắt) | 15 (15/0/0) | 2,53 / 2,61 / 3,77 / 4,01 | 0 | 0 | 15; 0,00 [0,00; 0,00] | 15 |
| B | Độ sâu hằng số | 00 (tắt/tắt) | 15 (15/0/0) | 8,25 / 2,61 / 29,08 / 46,23 | 2 | 2 | 15; +5,72 [0,00; +14,30] | 13 |

### Ảnh có nghiệm dịch ngang trên 1 m

| Tập | Nguồn độ sâu | HP/vòng | Ảnh | Độ dịch (m) | Sai số bật (m) | Sai số tắt (m) |
|---|---|---:|---|---:|---:|---:|
| A | 24 khối, nén muộn | 01 (tắt/bật) | IMG_3924.HEIC | 45,61 | 1,27 | 44,64 |
| A | 24 khối, nén muộn | 01 (tắt/bật) | IMG_3925.HEIC | 43,19 | 0,27 | 43,43 |
| A | 24 khối, nén muộn | 10 (bật/tắt) | d6 (4).jpg | 86,09 | 2,87 | 87,55 |
| A | 24 khối, nén muộn | 10 (bật/tắt) | d6 (6).jpg | 86,41 | 0,99 | 87,29 |
| A | 24 khối, nén muộn | 10 (bật/tắt) | d6 (9).jpg | 85,75 | 0,99 | 86,62 |
| A | 24 khối, nén muộn | 00 (tắt/tắt) | IMG_3924.HEIC | 45,61 | 1,27 | 44,64 |
| A | 24 khối, nén muộn | 00 (tắt/tắt) | IMG_3925.HEIC | 43,19 | 0,27 | 43,43 |
| A | 24 khối, nén muộn | 00 (tắt/tắt) | d6 (4).jpg | 86,09 | 2,87 | 87,55 |
| A | 24 khối, nén muộn | 00 (tắt/tắt) | d6 (6).jpg | 86,41 | 0,99 | 87,29 |
| A | Depth Pro đầy đủ | 01 (tắt/bật) | IMG_3924.HEIC | 44,05 | 0,40 | 43,86 |
| A | Depth Pro đầy đủ | 01 (tắt/bật) | IMG_3925.HEIC | 43,96 | 0,18 | 43,81 |
| A | Depth Pro đầy đủ | 00 (tắt/tắt) | IMG_3924.HEIC | 44,05 | 0,40 | 43,86 |
| A | Depth Pro đầy đủ | 00 (tắt/tắt) | IMG_3925.HEIC | 43,96 | 0,18 | 43,81 |
| A | 6 khối, nén sớm | 01 (tắt/bật) | IMG_3924.HEIC | 48,79 | 3,50 | 46,27 |
| A | 6 khối, nén sớm | 01 (tắt/bật) | IMG_3925.HEIC | 47,84 | 2,76 | 45,77 |
| A | 6 khối, nén sớm | 00 (tắt/tắt) | IMG_3924.HEIC | 48,79 | 3,50 | 46,27 |
| A | 6 khối, nén sớm | 00 (tắt/tắt) | IMG_3925.HEIC | 47,84 | 2,76 | 45,77 |
| A | Độ sâu hằng số | 01 (tắt/bật) | IMG_3924.HEIC | 48,72 | 3,49 | 46,23 |
| A | Độ sâu hằng số | 01 (tắt/bật) | IMG_3925.HEIC | 47,90 | 2,78 | 45,80 |
| A | Độ sâu hằng số | 00 (tắt/tắt) | IMG_3924.HEIC | 48,72 | 3,49 | 46,23 |
| A | Độ sâu hằng số | 00 (tắt/tắt) | IMG_3925.HEIC | 47,90 | 2,78 | 45,80 |
| B | 24 khối, nén muộn | 01 (tắt/bật) | IMG_3924.HEIC | 45,61 | 1,27 | 44,64 |
| B | 24 khối, nén muộn | 01 (tắt/bật) | IMG_3925.HEIC | 43,19 | 0,27 | 43,43 |
| B | 24 khối, nén muộn | 00 (tắt/tắt) | IMG_3924.HEIC | 45,61 | 1,27 | 44,64 |
| B | 24 khối, nén muộn | 00 (tắt/tắt) | IMG_3925.HEIC | 43,19 | 0,27 | 43,43 |
| B | Depth Pro đầy đủ | 01 (tắt/bật) | IMG_3924.HEIC | 44,05 | 0,40 | 43,86 |
| B | Depth Pro đầy đủ | 01 (tắt/bật) | IMG_3925.HEIC | 43,96 | 0,18 | 43,81 |
| B | Depth Pro đầy đủ | 00 (tắt/tắt) | IMG_3924.HEIC | 44,05 | 0,40 | 43,86 |
| B | Depth Pro đầy đủ | 00 (tắt/tắt) | IMG_3925.HEIC | 43,96 | 0,18 | 43,81 |
| B | 6 khối, nén sớm | 01 (tắt/bật) | IMG_3924.HEIC | 48,79 | 3,50 | 46,27 |
| B | 6 khối, nén sớm | 01 (tắt/bật) | IMG_3925.HEIC | 47,84 | 2,76 | 45,77 |
| B | 6 khối, nén sớm | 00 (tắt/tắt) | IMG_3924.HEIC | 48,79 | 3,50 | 46,27 |
| B | 6 khối, nén sớm | 00 (tắt/tắt) | IMG_3925.HEIC | 47,84 | 2,76 | 45,77 |
| B | Độ sâu hằng số | 01 (tắt/bật) | IMG_3924.HEIC | 48,72 | 3,49 | 46,23 |
| B | Độ sâu hằng số | 01 (tắt/bật) | IMG_3925.HEIC | 47,90 | 2,78 | 45,80 |
| B | Độ sâu hằng số | 00 (tắt/tắt) | IMG_3924.HEIC | 48,72 | 3,49 | 46,23 |
| B | Độ sâu hằng số | 00 (tắt/tắt) | IMG_3925.HEIC | 47,90 | 2,78 | 45,80 |

</details>

## Tái lập

Chạy chuan_bi.py, sao_bo_giai.py trong thư mục này để dựng đầu vào và bản sao bộ giải. Gói Colab gồm đầu vào JSON, quy tắc và mã chạy. Giải nén rồi gọi python -B -u chay.py. Có thể dựng lại báo cáo bằng viet_bao_cao.py trên kết quả đã tải về.
