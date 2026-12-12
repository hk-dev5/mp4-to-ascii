
# MP4 to ASCII Video Player (Co Am Thanh)

Cong cu dong lenh viet bang Python giup chuyen doi va phat truc tiep video .mp4 duoi dang ky tu ASCII tren Terminal hoac Command Prompt, kem am thanh dong bo qua ffplay.

## 1. Cau truc thu muc

mp4-to-ascii/
├── ascii_video.py
├── video.mp4
└── README.md

## 2. Cai dat

Tren Linux (Kali / Ubuntu / Debian):
sudo apt update && sudo apt install -y python3-opencv ffmpeg

Neu dung venv:
python3 -m venv .venv && source .venv/bin/activate && pip install opencv-python

Tren Windows (PowerShell / CMD):
1. Cai Python (nho tich Add python.exe to PATH).
2. Chay lenh:
pip install opencv-python
winget install Gyan.FFmpeg

Luu y tren Windows: Sau khi cai FFmpeg, dong cua so terminal cu va mo cua so moi de nhan lenh ffplay.

## 3. Cach dua file .mp4 vao

Cach 1 - Copy file .mp4 vao cung thu muc va dat ten la video.mp4:
Linux:
cp "/duong/dan/video_cua_ban.mp4" ./video.mp4

Windows (PowerShell):
Copy-Item "D:\Duong\Dan\video_cua_ban.mp4" .\video.mp4

Cach 2 - Giu nguyen ten hoac o thu muc khac:
Truyen thang duong dan file khi chay lenh o muc 4.

## 4. Cach chay

Linux:
python3 ascii_video.py
python3 ascii_video.py video.mp4 100
python3 ascii_video.py "/duong/dan/clip hay.mp4" 80

Windows:
python ascii_video.py
python ascii_video.py video.mp4 100
python ascii_video.py "D:\Duong\Dan\clip hay.mp4" 80

Dung phat: Nhan Ctrl + C.

## 5. Tao video mau de test nhanh

Linux:
ffmpeg -y -f lavfi -i testsrc=duration=5:size=320x240:rate=24 -f lavfi -i sine=frequency=440:duration=5 -c:v libx264 -pix_fmt yuv420p -c:a aac video.mp4 && python3 ascii_video.py video.mp4 80

Windows (PowerShell):
ffmpeg -y -f lavfi -i testsrc=duration=5:size=320x240:rate=24 -f lavfi -i sine=frequency=440:duration=5 -c:v libx264 -pix_fmt yuv420p -c:a aac video.mp4; python ascii_video.py video.mp4 80

## 6. Xu ly loi thuong gap

- No module named 'cv2': Chua cai OpenCV. Chay sudo apt install python3-opencv (Linux) hoac pip install opencv-python (Windows).
- Khong mo duoc file: Sai ten file hoac sai duong dan. Kiem tra bang ls (Linux) hoac dir (Windows).
- Co hinh nhung khong co tieng: Chua cai ffplay hoac may ao (VM) tat audio. Kiem tra lai cai dat Audio cua VM.
- Hinh vo khung / tran dong: Giam tham so do rong xuong 70-80 hoac thu nho co chu terminal.
- Bi giat tren Windows: Dung Windows Terminal va giam do rong xuong 75-80.
