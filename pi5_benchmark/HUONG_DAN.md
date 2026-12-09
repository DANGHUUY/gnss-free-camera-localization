# Đo trên Pi 5 8 GB

## Mang theo (USB)

Thư mục gốc trên máy tính: `...\bài báo anh tài\optimization argon`

| Mang | Nằm ở | Dung lượng | Cần khi |
|---|---|---|---|
| `DO_PI_24` | `bài báo\paper-workspace\output\processing\DO_PI_24` | 146 MB | luôn luôn; ảnh nằm ở `data/images/development_15`, chép cùng và giữ nguyên vị trí tương đối (`pi5_benchmark` và `data` cạnh nhau) |
| `V7_Plus2_RaspberryPi5.tar.gz` | thư mục gốc | 2,1 GB | Pi đã bị xóa mã cũ |

Chưa biết Pi còn mã cũ không thì **mang cả hai**.

Mang thêm: nguồn đúng chuẩn Pi 5, quạt hoặc tản nhiệt.

## Bước 0: xem Pi còn mã cũ không

```sh
ls ~/V7_Plus2_RaspberryPi5/checkpoint
```

- Hiện `depth_pro.pt` → **trường hợp A**.
- Báo `No such file` → **trường hợp B**.

## Trường hợp A: còn mã cũ

Chép thư mục `DO_PI_24` vào thư mục nhà (cạnh `V7_Plus2_RaspberryPi5`).

## Trường hợp B: đã bị xóa

Cần trống khoảng 6 GB (`df -h ~`). Chép `V7_Plus2_RaspberryPi5.tar.gz` và `DO_PI_24` vào thư mục nhà, rồi giải nén:

```sh
cd ~
tar -xzf V7_Plus2_RaspberryPi5.tar.gz
```

Không cần cài gì, không cần mạng.

## Chạy (A và B giống nhau)

Tắt trình duyệt và phần mềm khác trước.

```sh
cd ~/DO_PI_24
```

**1. Kiểm máy** (khoảng 1 phút). Phải hiện `SAN SANG`:

```sh
sh do.sh --kiem
```

**2. Thử một ảnh** (vài phút). Phải hiện `XONG`:

```sh
sh do.sh --thu
```

**3. Đo đầy đủ** (ước tính 20–30 phút):

```sh
sh do.sh
```

Nếu sắp hết giờ, `Ctrl+C` được: kết quả đã ghi sau từng ảnh. Ngay vòng 1 là đã có đủ 15 ảnh cho cả hai bản.

## Mang về

Cả thư mục `~/DO_PI_24/ket_qua`.

## Gặp lỗi

Chụp màn hình gửi lại. Nếu gói `V7_Plus2_RaspberryPi5` nằm chỗ khác:

```sh
sh do.sh --kiem --goi /duong/dan/V7_Plus2_RaspberryPi5
```

Cột `throttled` khác `0x0` nghĩa là Pi bị nóng hoặc thiếu điện: kiểm nguồn và quạt rồi đo lại.
