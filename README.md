# Video MP4 sang ASCII (Có Âm Thanh)

Công cụ dòng lệnh viết bằng Python giúp chuyển đổi và phát trực tiếp video `.mp4` dưới dạng ký tự **ASCII** ngay trên Terminal / Command Prompt, hỗ trợ đồng bộ âm thanh theo thời gian thực thông qua `ffplay`.

## Tính năng chính
- Chuyển đổi từng khung hình (frame) video sang ký tự ASCII theo mức độ sáng tối.
- Tự động điều chỉnh tỷ lệ khung hình để ký tự không bị kéo giãn theo chiều dọc.
- Phát âm thanh gốc của video chạy ngầm và tự động nhảy frame nếu máy render chậm, giúp hình và tiếng luôn khớp nhịp.
- Hoạt động trên cả **Linux** (Kali, Ubuntu, Debian...) và **Windows**.

---

## 1. Cấu trúc thư mục

Đặt file code và file video `.mp4` trong cùng một thư mục để chạy nhanh nhất:

```text
mp4-to-ascii/
├── ascii_video.py    # Mã nguồn chính
├── video.mp4         # File video của bạn (có thể đặt tên khác)
└── README.md         # File hướng dẫn này
