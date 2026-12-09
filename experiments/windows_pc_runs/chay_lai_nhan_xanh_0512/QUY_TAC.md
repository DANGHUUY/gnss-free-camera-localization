# Chạy lại ghép mốc (H2) và camera nghiêng bằng nhãn xanh (05/12/2026, viết TRƯỚC khi giải)

Người dùng yêu cầu. Không đổi phương pháp, tham số, tiêu chí so với đợt cũ. Không sửa tệp cũ.

## Đầu vào
- Khung của `doi_chung_cung_tien_nghiem\dau_vao\dau_vao.json` (S3 = bộ A, S4B = bộ B).
- Thay điểm ảnh bằng nhãn xanh và độ sâu bằng đúng độ sâu của lượt `nhan_xanh` (`z_moi`: đầy đủ, 24 muộn, 6 khối). Độ sâu hằng giữ [1,1,1].
- Kiểm bắt buộc trước khi giải: W1 (4 nguồn độ sâu) và PnP-H0 trên đầu vào mới phải trùng cột "mới" của `nhan_xanh\KET_QUA.json` (lệch <= 1e-3 m).

## Ghép mốc (như `huong_1_4\h2_ghep_moc.py`, SIGMA_D = 0,10)
- Giả thuyết PnP-H0 giải lại cho ảnh có đổi điểm; ảnh không đổi điểm dùng lại giả thuyết cũ (cùng pixel, H, f).
- Nguồn: chỉ hình học, đầy đủ, 24 muộn, 6 khối, hằng, lý tưởng. 24 sớm KHÔNG chạy lại (đã loại vì không tái lập được).
- Tiêu chí cũ: tăng ít nhất 3 ảnh đúng so với hình học VÀ làm hỏng tối đa 1 ảnh.

## Camera nghiêng (như `camera_nghieng\QUY_TAC.md`)
- Bộ A, B; |δ| = 0, 0,5, 1, 1,5, 2, 5, 10 độ (hai dấu). PnP-H0, PnP-Hr, W1 24 muộn, W1 6 khối, W1 hằng.
- Video không chạy lại (đầu vào video không liên quan nhãn xanh); dùng số cũ.
- Tiêu chí cũ: tại 5 độ, ở cả ba tập: W1 24 muộn <= 0,9 x PnP-H0 VÀ W1 24 muộn < W1 hằng.

## Kèm theo (nhẹ)
- Sai số tỷ lệ độ sâu tại mốc trên đầu vào mới (cách tính như `huong_1_4\bang_tong_hop.py`).

## Không chạy lại
Ghép PnP + độ sâu, tự chọn bộ mốc (đã không đạt), H1, H1b.

## Ghi chú sau kiểm đầu vào, trước khi giải giả thuyết và camera nghiêng
- 150 số đối chiếu: lệch lớn nhất 2,15 mm, VƯỢT ngưỡng 1 mm viết ở trên. Hai hệ ENU (đầu vào 02/12 và bước 1) lệch nhau tối đa 0,3 mm ở vị trí mốc so với máy; coi đó là nguồn lệch (chưa chứng minh riêng). Lệch cỡ mm không ảnh hưởng kết luận, nên vẫn chạy.
- Thêm một ảnh đối chứng không đổi điểm (A, IMG_3645) để so giả thuyết giải trên Colab với giả thuyết cũ.
