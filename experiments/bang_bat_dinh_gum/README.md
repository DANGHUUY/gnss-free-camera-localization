# GUM Monte Carlo — hướng dẫn ngắn

Script tái lập ngân sách bất định cho 15 ảnh S3, với W1 `p24_late` và PnP-H0. Dữ liệu đầu vào và solver được đọc từ `output/processing`; không chạy lại Depth Pro. Phép tính chính chạy local bằng Python 3.9; chỉ thăm dò Colab CPU (2 lõi, Python 3.13), không chuyển dữ liệu hay Monte Carlo lên đó. Hạt giống mặc định là 42.

## Chạy

```powershell
py -3.9 -B run_gum_monte_carlo.py --M 2000 --workers 7
```

`--M` chấp nhận 1–10000, mặc định 2000. `--workers` chấp nhận 1–7 để giữ mức dùng CPU tối đa 7/8 lõi. Trước mô phỏng đầy đủ, script chạy pilot nhỏ trên cả hai solver, in thời gian pilot và ước lượng runtime thực tế từ tốc độ đo được. Chỉ kiểm tra pilot, không chạy mô phỏng đầy đủ:

```powershell
py -3.9 -B run_gum_monte_carlo.py --pilot --pilot-M 1 --workers 2
```

Lượt đầy đủ (M=2000, seed=42, 7 workers) mất khoảng 64 phút theo thời gian thực; phần Monte Carlo song song được script ghi nhận 0,99 giờ. Máy có 8 lõi logic; số worker bị chặn ở 7 và các luồng BLAS/OpenMP bị đặt về 1.

## Tham số và nhãn

- `u_H`: σ=0,15 m [MEASURED] và σ=1,0 m [ASSUMED], hai case được tách dòng.
- `u_tilt`: roll và pitch lấy mẫu độc lập, mỗi trục σ=2° [ASSUMED]. Helper `xoay()` chỉ có phép quay 2D quanh tâm ảnh nên hai góc cộng thành một góc tổng; đây là proxy mặt phẳng ảnh, không tách được tác động vật lý của hai trục và không phải mô hình phối cảnh nghiêng camera.
- `u_pixel`: σ=8 px [ASSUMED], độc lập theo từng mốc và trục.
- `u_focal`: σ=25 px [ASSUMED].
- `u_landmark`: u_pin=0,8 m [PLACEHOLDER, CHƯA ĐO], u_map=1,5 m [ASSUMED]; σ_tree mặc định `sqrt(0.8²+1.5²)=1.7 m` là giả định tổng hợp. Độ nhạy σ_tree=0,5/1,0/2,0 m [ASSUMED] chỉ chạy riêng cho OAT landmark.
- `u_comp`: [MEASURED], σ riêng từng mốc từ tỷ lệ `z/sum(z)` giữa p24_late và day_du; dùng lognormal độc lập từng mốc, giữ trung bình hệ số nhiễu bằng 1. Nhiễu này không áp dụng cho PnP-H0. Mức đồng đều 4,1% là so sánh dự phòng [ASSUMED] cho IMG20261023121101.
- Mỗi `u_j` và `u_c` là `sqrt(var(E)+var(N))`, centered quanh trung bình Monte Carlo. Bias E/N được xuất riêng; đóng góp OAT là `u_j²/sum(u_k²)`. `u_cam_ref` được tách riêng, còn `u_total_eval=sqrt(u_c²+u_cam_ref²)`.

## Tệp đầu ra

- `gum_per_image.csv`: sai số danh định, các u, U (k=2), bias E/N, tỷ phần phương sai OAT và độ nhạy σ_tree theo ảnh/case.
- `gum_budget_table.md`: trung vị, IQR, max theo 15 ảnh và ba cụm; gồm đối chiếu ảnh 121101.
- `gum_quet_H_nghieng.md`: quét lệch H và roll/pitch riêng cho hai solver.
- `gum_tree_sensitivity.csv`: dữ liệu dài của độ nhạy landmark.
- `gum_pnp_warm_validation.csv`: đối chiếu warm-start PnP với lưới khởi tạo đầy đủ trên 15 mẫu nhiễu.

## Giới hạn

Chưa mô hình hóa nhiễu của chính Depth Pro hoặc nghiêng tòa nhà trên ảnh vệ tinh. u_cam_ref của cụm thứ ba chưa đo và tạm bằng 0.
