# Terminal ASCII / UTF-8 Media Player

Phát video **MP4**, hiển thị ảnh (**PNG, JPG, JPEG, SVG**) và stream **webcam** trực tiếp trên terminal (hỗ trợ cả **Windows**, **Linux** và **macOS**) dưới dạng ký tự **ASCII** hoặc **UTF-8**, hỗ trợ **chữ màu RGB 24-bit** (không tô nền) hoặc **không màu**, đồng bộ âm thanh qua `ffplay` và tua nhanh/lùi video bằng phím mũi tên.

## Cài đặt

```bash
pip install opencv-python
```

### Công cụ hỗ trợ mở rộng (tùy chọn)
- **Có âm thanh khi xem video MP4:** Cài `ffmpeg` (bao gồm `ffplay`) và thêm vào `PATH`. Nếu thiếu `ffplay`, video vẫn phát nhưng không có tiếng.
  - **Windows:** `winget install Gyan.FFmpeg` (sau đó mở lại terminal).
  - **Linux (Ubuntu/Debian/Kali):** `sudo apt install ffmpeg`
  - **macOS:** `brew install ffmpeg`
- **Hỗ trợ file `.svg`:** Cài `cairosvg` (`pip install cairosvg`) hoặc cài `inkscape` / `rsvg-convert` trên hệ điều hành.

## Cách dùng

```bash
python3 player.py [nguồn] [tùy chọn]
python3 player.py -h
python3 player.py --help
```

*(Trên Windows, nếu cài Python từ trang chủ, dùng `python player.py ...` thay cho `python3 player.py ...`.)*

### Bảng tùy chọn dòng lệnh

| Tùy chọn | Tham số | Mô tả | Mặc định |
| :--- | :--- | :--- | :--- |
| `-4`, `--mp4` | `FILE` | Phát file video MP4 trên terminal | `video.mp4` *(nếu không truyền nguồn)* |
| `-p`, `--image` | `FILE` | Hiển thị ảnh tĩnh (`png`, `jpg`, `jpeg`, `svg`) trên terminal | — |
| `-w`, `--webcam` | `[CAM]` | Mở webcam trực tiếp trên terminal (truyền số `0`, `1`... hoặc đường dẫn thiết bị) | `0` |
| `-s`, `--size` | `W-H` hoặc `W` | Kích thước hiển thị dạng `RỘNG-CAO` (vd: `128-64`) hoặc chỉ `RỘNG` (vd: `140`, tự tính chiều cao theo tỉ lệ) | `140` |
| `-f`, `--fps` | `FPS` | Số khung hình mỗi giây (`1` trở lên) | `60` |
| `-ac`, `--ascii` | — | Dùng bộ ký tự ASCII chuẩn (` .:-=+*#%@`) | Bật |
| `-u8`, `--utf8` | — | Dùng bộ ký tự UTF-8 chuyển sắc mịn (` .·:=+*#%@█`) | Tắt |
| `-c`, `--color` | — | Hiển thị chữ màu RGB 24-bit (không tô nền màu) | Bật |
| `-nc`, `--no-color` | — | Hiển thị ký tự không màu (màu mặc định của terminal) | Tắt |
| `--seek` | `SEC` | Số giây tua lùi / tua tới mỗi lần bấm phím mũi tên | `5.0` |
| `--bg` | — | Cờ giữ tương thích ngược với cú pháp cũ | Tắt |

> Bạn có thể dùng `-4 file.mp4` / `-p anh.png` hoặc truyền trực tiếp tên file (vd: `python3 player.py photo.jpg`). Nếu không truyền nguồn, script tìm `video.mp4` ở thư mục hiện tại.

## Ví dụ

```bash
# Linux / macOS
python3 player.py -4 video.mp4 -s 128-64 -f 30 -ac -c
python3 player.py -4 video.mp4 -s 140 -f 60 -u8 -c
python3 player.py -4 video.mp4 -s 128-64 -f 30 -u8 -nc --seek 10
python3 player.py -p photo.jpg -s 120-40 -u8 -c
python3 player.py -p logo.svg -s 100 -ac -nc
python3 player.py -w -s 128-64 -f 30 -ac -c
python3 player.py -w 1 -s 128-64 -f 30 -u8 -nc

# Windows (CMD / PowerShell / Windows Terminal)
python player.py -4 video.mp4 -s 128-64 -f 30 -u8 -c
python player.py -w -s 128-64 -f 30 -ac -c
```

## Phím điều khiển & Lưu ý

- **Mũi tên Trái (`←`) / Phải (`→`):** Tua lùi / tua tới video theo `--seek` và đồng bộ lại âm thanh qua `ffplay`.
- **`Ctrl + C`:** Dừng phát, giải phóng thiết bị và khôi phục con trỏ cùng trạng thái terminal.
- **Tương thích Windows:** Script tự động kích hoạt chế độ màu ANSI và đọc phím mũi tên qua `msvcrt`. Nên chạy bằng **Windows Terminal** (thay vì CMD cũ) để hiển thị màu mượt và không lỗi font UTF-8 (`-u8`).
- **Tỉ lệ khung hình:** Nhập `W-H` (như `-s 64-64`) sẽ ép đúng số cột và hàng nên có thể hơi méo tỉ lệ; chỉ nhập chiều rộng (như `-s 128`) sẽ tự giữ tỉ lệ cân đối hơn.
- **Hiệu năng & Font:** Đặt `-f` khớp với FPS thực của video (thường `30` hoặc `60`) để chạy mượt; nếu dùng `-u8` bị lỗi ký tự, hãy chọn font hỗ trợ Unicode Block Elements hoặc dùng `-ac`.
