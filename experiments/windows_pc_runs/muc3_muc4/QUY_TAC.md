
# Quy tắc đặt trước cho mục 3 và 4

Chốt trước lần gọi bộ giải đầu tiên. Khóa nội dung bằng SHA-256. Việc thay đổi giao thức sau khi thấy kết quả phải được ghi riêng là “thêm sau”. Chỉ tạo tệp mới trong thư mục này. Giữ Word, cấu hình, bộ giải và kết quả lịch sử nguyên vẹn.

## Đầu vào và kiểm tra bắt buộc

- Tập Bảng 2 gồm đúng 15 ảnh từ manifest và sáu tệp số liệu trong gói `bang2_diem_cham_moi_colab.zip`. Chọn hàng `xanh` nếu manifest đánh dấu ảnh đã đổi điểm, ngược lại chọn `v2`. Ghép ID mốc, điểm ảnh, GPS, ENU, tiêu cự, kích thước và vị trí tham chiếu với đầu vào S2 đã dùng để tính cột khảo sát. Riêng d9_newest dùng H = 14,87 m như lần chốt Colab, mọi giá trị H khác theo cấu hình của Bảng 2.
- Dùng độ sâu lưu đúng ảnh, cấu hình và chế độ lấy mốc. Bộ ba theo ảnh A và bộ tối ưu B lấy từ bản nhãn xanh của 15 ảnh ba mốc, dùng `z_moi` và dựng lại hình học như `chay_nhan_xanh.py` / bản dH = 0 đã tái lập. B chọn bằng vị trí tham chiếu. Độ sâu hằng là vector 1. Độ sâu lý tưởng tính thành z dọc trục quang từ cự ly hình học và tia ngắm đã lưu, theo cách tính Bảng 2. Chỉ đối chứng lý tưởng được dùng vị trí tham chiếu làm đầu vào độ sâu. PnP-H0 giữ H đầu vào và roll = 0, không dùng độ sâu.
- Độ sâu đầy đủ cho Mục 4 chỉ dùng nơi có giá trị đã lưu khớp từng điểm ảnh, nội tại và đúng ảnh. Thiếu một mốc làm ca đó thiếu dữ liệu. Ghi riêng “thiếu độ sâu”, “không nghiệm” và nghiệm hữu hạn. Không pha nguồn từ ảnh gần giống, không nội suy độ sâu thiếu, không chạy Depth Pro. Đợt chấm được mô tả đúng theo người dùng: 15 ảnh đã được agent chấm lại và người dùng kiểm. Ghi đối chiếu tệp/đợt nhãn theo dấu vết có thật, không coi là hai người chấm độc lập hoặc mù.
- Tái lập bằng bộ giải gốc và bằng bản sao với cả hai cờ bật, trước khi chạy các phép đối chiếu. Mỗi tập phải đủ 15 nghiệm ở hai phương pháp được chốt. Trung bình W1 24 muộn / W1 hằng số phải lệch không quá 0,01 m lần lượt so với Bảng 2 **3,742 / 3,583**, A **4,55 / 8,22**, B **2,42 / 2,53**. Ưu tiên đối chiếu thêm từng ảnh với dữ liệu lưu, và kiểm bản sao cả hai cờ bật cho vị trí khớp bộ giải gốc ở mức 10⁻⁸ m. Không qua cổng thì dừng thí nghiệm và báo số lệch, không đổi điều kiện để hợp thức hóa.
- Chạy hình học trên Colab CPU CLI theo yêu cầu đã có, một luồng tính số và ưu tiên BelowNormal ở máy Windows hoặc nice +10 trên Linux. Dùng liên kết một CPU nếu runtime hỗ trợ. Không chạy infer, không tải checkpoint. Giới hạn tải theo máy ở khoảng 90%, dành tối thiểu một vCPU còn trống nếu có hai. Tệp từ máy người dùng chỉ gồm đầu vào số tối thiểu và bản sao mã liên quan.

## Mục 3 - So sánh trên cùng ảnh

1. Đủ 4–5 mốc, giữ đúng thứ tự mốc của dữ liệu.
2. Quy tắc chính: bộ ba có diện tích tam giác pixel lớn nhất, lấy bộ đầu theo thứ tự từ điển của vị trí mốc trong cấu hình nếu hòa, đúng cách P3P hiện dùng. Một bộ chung cho các nguồn độ sâu.
3. Mọi bộ ba: duyệt đúng một lần mỗi tổ hợp, thứ tự cấu hình, tính sai số trung bình trong từng ảnh rồi lấy trọng số bằng nhau giữa ảnh. Với tương phản, tính hiệu trên đúng bộ ba chung có nghiệm của hai phương pháp. So sánh thay đổi đủ → ba mốc bằng hiệu của hai hiệu so với hằng số trên cùng ảnh.
4. Ba quy tắc khám phá, độc lập với nguồn độ sâu: (a) tối đa hóa góc trong nhỏ nhất của tam giác pixel; (b) tối đa hóa khoảng cách ENU ngang nhỏ nhất của ba cạnh; (c) tối đa hóa diện tích tam giác ENU ngang. Chọn bộ đầu theo thứ tự cấu hình khi hòa, trường hợp cạnh pixel suy biến cho điểm 0 ở (a). Báo cả ba, gắn nhãn khám phá và chỉ xác nhận giá trị trên ảnh mới. Không dùng H, vị trí tham chiếu hay sai số để chọn bộ.
5. Nguồn: 24 muộn, 6 sớm, hằng số, lý tưởng và đối chứng PnP-H0. Ở phần lặp lại trên tập 15 ảnh ba mốc, chỉ lấy ảnh có ít nhất 4 mốc có GPS, cùng điểm ảnh và đủ z lưu từ đúng ảnh, nội tại và đợt nhãn cho cả 24 muộn và 6 sớm. Để so công bằng theo số mốc, 24 muộn phải dùng cùng một lượt hoặc có bằng chứng độ sâu tại cùng mốc trùng khi đổi tổ hợp; độ sâu phụ thuộc bộ mốc mà không ghép được thành vector chung thì ghi thiếu. Báo ảnh đủ/thiếu, nguồn và trường hợp ảnh chụp trùng với Bảng 2; không gọi phần trùng là kiểm chứng độc lập.
6. Vị trí đặt máy xác định từ tọa độ tham chiếu địa lý hoặc ENU quy về cùng gốc, không đếm các gốc ENU cục bộ. Báo mô tả cho ba vị trí đã xác nhận trên tập A/B. Nếu Bảng 2 có thêm vị trí đứng, báo đủ từng vị trí có tọa độ riêng và nói rõ vị trí nào trùng/khác với ba vị trí A/B, không ép ảnh vào nhóm sai.

## Mục 4 - Bật/tắt thành phần

- Ba tập: A, B và Bảng 2. Bốn tổ hợp nửa mặt phẳng bật/tắt × năm vòng bổ sung bật/tắt. Giữ vòng khởi tạo cơ sở, vòng lặp, hàm mất mát, ràng buộc khác, cách xử lý ngoài lệ và chỉ số như mã gốc. Cờ mặc định bật cả hai, chỉ dùng bản sao mã nguồn có xác minh SHA-256.
- Tắt nửa mặt phẳng là bỏ tác động ở lọc hạt giống, giảm bước và ưu tiên nghiệm sau tối ưu ở mọi đường thực thi có thể đi tới, kể cả lượt tính lại khi bỏ ngoài lệ. Không dùng nửa mặt phẳng để xếp hạng khi tắt. Có thể ghi chẩn đoán hình học nếu giá trị đó không chi phối nghiệm. Liệt kê nơi sửa theo dòng bản sao.
- Ba nguồn Depth Pro: 24 muộn, đầy đủ, 6 sớm. Đối chứng hằng số. So mỗi tổ hợp với cả hai cờ bật trên cùng tập, ảnh và nguồn. Ghi số ảnh dịch ngang nghiệm >1 m và liệt kê từng ảnh, độ dịch, sai số trước/sau. Báo số ô đổi nghiệm và số ô thất bại. Hiệu riêng của từng thành phần xem từ các đối chiếu tắt đơn; tắt đôi dùng để kiểm tổ hợp. Mức dịch nghiệm bằng hoặc dưới 10⁻⁶ m coi là trùng số.

## Thống kê và sản phẩm

- Sai số ngang là chuẩn L2 giữa nghiệm ENU và tham chiếu cùng gốc. TB, TV, P90 theo nội suy tuyến tính và Max trên nghiệm hữu hạn. Đếm số ca ≤ 5 m, >20 m, thiếu dữ liệu và không nghiệm theo số mốc như yêu cầu. Với mọi bộ ba báo thêm các đếm thô theo ca, còn TB/TV/P90/Max chính tính trên TB từng ảnh. Nhật ký giữ mọi giá trị, kể cả sai số lớn.
- Bootstrap cặp theo ảnh: 10.000 lượt có hoàn lại, seed 20261205, phân vị 2,5/97,5%, dùng các ảnh chung đủ kết quả theo từng tương phản. Áp dụng cho 24 muộn − hằng số, 24 muộn − PnP-H0, thay đổi chênh lệch đủ → ba mốc và mỗi lựa chọn tắt − bật đủ. Không dùng 120 bộ ba như mẫu độc lập. Ghi n và chênh theo vị trí, với vài vị trí thì KTC theo ảnh chỉ mô tả dữ liệu hiện có.
- KET_QUA.json lưu đầu vào nhận diện ca, nghiệm, trạng thái, sai số và tóm tắt. KET_QUA.md nêu bảng chính, trả lời câu hỏi, giới hạn, các ảnh đổi nghiệm, đề xuất tối đa một bảng và vài câu cho mỗi mục, cùng chỗ trong bản Word đang cần cân nhắc sửa. Cấu hình đề xuất vẫn là đúng ba mốc. Không kết luận chung rằng phương pháp của bài tốt hơn PnP.

