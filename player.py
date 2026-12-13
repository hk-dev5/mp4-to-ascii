import argparse
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
import cv2

if os.name == "nt":
    import msvcrt

    os.system("")
else:
    import termios
    import tty

ASCII_CHARS = " .:-=+*#%@"
UTF8_CHARS = " .·:=+*#%@█"


def build_lut(chars):
    scale = (len(chars) - 1) / 255.0
    return [chars[int(i * scale)] for i in range(256)]


ASCII_LUT = build_lut(ASCII_CHARS)
UTF8_LUT = build_lut(UTF8_CHARS)

R_FG = [f"\x1b[38;2;{i};" for i in range(256)]
G_MID = [f"{i};" for i in range(256)]
B_FG = [f"{i}m" for i in range(256)]


class KeyReader:
    """Doc phim mui ten trai/phai khong lam dung vong lap."""

    def __init__(self):
        self.enabled = False
        self.fd = None
        self.old_settings = None

    def __enter__(self):
        if os.name != "nt" and sys.stdin.isatty():
            self.fd = sys.stdin.fileno()
            self.old_settings = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)
            self.enabled = True
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.enabled and self.fd is not None and self.old_settings is not None:
            termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)

    def poll_seek(self):
        """Tra ve -1 (tua lui), +1 (tua toi), hoac 0 (khong bam)."""
        if os.name == "nt":
            direction = 0
            while msvcrt.kbhit():
                ch = msvcrt.getch()
                if ch in (b"\xe0", b"\x00") and msvcrt.kbhit():
                    code = msvcrt.getch()
                    if code == b"K":  # Left arrow
                        direction = -1
                    elif code == b"M":  # Right arrow
                        direction = 1
            return direction

        if not self.enabled:
            return 0

        direction = 0
        while select.select([self.fd], [], [], 0)[0]:
            ch = os.read(self.fd, 1)
            if ch == b"\x1b":
                if select.select([self.fd], [], [], 0.01)[0]:
                    nxt = os.read(self.fd, 1)
                    if nxt == b"[" and select.select([self.fd], [], [], 0.01)[0]:
                        code = os.read(self.fd, 1)
                        if code == b"D":  # Left
                            direction = -1
                        elif code == b"C":  # Right
                            direction = 1
        return direction


def parse_size(size_str, frame_shape=None, default_width=140):
    """Phan tich chuoi kich thuoc dang 'WIDTH-HEIGHT' hoac 'WIDTH'."""
    if not size_str:
        width = default_width
        height = None
    elif "-" in size_str:
        parts = size_str.split("-", 1)
        try:
            width = int(parts[0])
            height = int(parts[1])
        except ValueError as exc:
            raise argparse.ArgumentTypeError(
                f"Kich thuoc khong hop le: '{size_str}'. Dung dang WIDTH-HEIGHT (vd: 128-64)."
            ) from exc
        if width <= 0 or height <= 0:
            raise argparse.ArgumentTypeError("Chieu rong va chieu cao phai lon hon 0.")
    else:
        try:
            width = int(size_str)
        except ValueError as exc:
            raise argparse.ArgumentTypeError(
                f"Kich thuoc khong hop le: '{size_str}'."
            ) from exc
        if width <= 0:
            raise argparse.ArgumentTypeError("Chieu rong phai lon hon 0.")
        height = None

    if height is None and frame_shape is not None:
        h, w = frame_shape[:2]
        height = max(1, int(width * (h / max(1, w)) * 0.52))

    return width, max(1, height or 40)


def frame_to_text(frame, width=140, height=None, charset="ascii", color=True):
    h, w = frame.shape[:2]
    new_w, new_h = parse_size(
        f"{width}-{height}" if height is not None else str(width),
        frame_shape=(h, w),
        default_width=width,
    )

    small = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB) if color else None
    lut = UTF8_LUT if charset == "utf8" else ASCII_LUT

    out_lines = []
    for r in range(new_h):
        g_row = gray[r]
        if not color:
            out_lines.append("".join(lut[int(g_row[c])] for c in range(new_w)))
            continue

        rgb_row = rgb[r]
        prev = None
        buf = []

        for c in range(new_w):
            ch = lut[int(g_row[c])]
            red, green, blue = int(rgb_row[c, 0]), int(rgb_row[c, 1]), int(rgb_row[c, 2])

            if ch == " ":
                if prev is not None:
                    buf.append("\x1b[0m")
                    prev = None
                buf.append(" ")
                continue

            key = (red, green, blue)
            if key != prev:
                buf.append(f"{R_FG[red]}{G_MID[green]}{B_FG[blue]}")
                prev = key

            buf.append(ch)

        buf.append("\x1b[0m")
        out_lines.append("".join(buf))

    return "\r\n".join(out_lines)


def load_image_file(path):
    """Doc anh png, jpg, jpeg, svg thanh frame BGR cua OpenCV."""
    if not os.path.exists(path):
        print("Khong tim thay file anh:", path)
        return None

    ext = os.path.splitext(path)[1].lower()
    if ext == ".svg":
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp_png = tmp.name
        try:
            rendered = False
            try:
                import cairosvg  # type: ignore

                cairosvg.svg2png(url=path, write_to=tmp_png)
                rendered = True
            except Exception:
                pass

            if not rendered and shutil.which("inkscape"):
                subprocess.run(
                    ["inkscape", path, "--export-type=png", f"--export-filename={tmp_png}"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
                rendered = os.path.exists(tmp_png) and os.path.getsize(tmp_png) > 0

            if not rendered and shutil.which("rsvg-convert"):
                with open(tmp_png, "wb") as out_f:
                    subprocess.run(
                        ["rsvg-convert", path],
                        stdout=out_f,
                        stderr=subprocess.DEVNULL,
                        check=False,
                    )
                rendered = os.path.exists(tmp_png) and os.path.getsize(tmp_png) > 0

            if not rendered:
                print(
                    "Khong render duoc file .svg. Cai 'cairosvg', 'inkscape' hoac 'rsvg-convert'."
                )
                return None

            return cv2.imread(tmp_png, cv2.IMREAD_COLOR)
        finally:
            if os.path.exists(tmp_png):
                os.remove(tmp_png)

    return cv2.imread(path, cv2.IMREAD_COLOR)


def stop_audio(audio):
    if audio and audio.poll() is None:
        audio.terminate()
        audio.wait()


def start_audio(path, start_sec=0.0):
    if not shutil.which("ffplay"):
        return None
    cmd = ["ffplay", "-nodisp", "-vn", "-autoexit", "-loglevel", "error"]
    if start_sec > 0.05:
        cmd.extend(["-ss", f"{start_sec:.2f}"])
    cmd.append(path)
    return subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def play_image(path, width=140, height=None, charset="ascii", color=True):
    frame = load_image_file(path)
    if frame is None:
        return

    sys.stdout.write("\x1b[?25l\x1b[2J\x1b[H")
    rendered = frame_to_text(frame, width=width, height=height, charset=charset, color=color)
    sys.stdout.write(rendered + "\r\n")
    sys.stdout.flush()

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[?25h\x1b[0m\r\n")
        sys.stdout.flush()


def play_webcam(cam_source="0", width=140, height=None, target_fps=30, charset="ascii", color=True):
    source = int(cam_source) if str(cam_source).isdigit() else cam_source
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print("Khong mo duoc webcam:", cam_source)
        return

    fps = max(1.0, float(target_fps))
    delay = 1.0 / fps

    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()

    try:
        while True:
            loop_start = time.perf_counter()
            ret, frame = cap.read()
            if not ret:
                break

            rendered = frame_to_text(frame, width=width, height=height, charset=charset, color=color)
            sys.stdout.write("\x1b[H" + rendered + "\r\n")
            sys.stdout.flush()

            elapsed = time.perf_counter() - loop_start
            if elapsed < delay:
                time.sleep(delay - elapsed)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        sys.stdout.write("\x1b[?25h\x1b[0m\r\n")
        sys.stdout.flush()


def play_video(
    path, width=140, height=None, target_fps=60, seek_sec=5.0, charset="ascii", color=True
):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        print("Khong mo duoc file:", path)
        return

    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = max(1.0, min(src_fps, float(target_fps)))
    delay = 1.0 / fps
    step_frames = max(1, int(round(seek_sec * src_fps)))

    idx = 0
    audio = start_audio(path, 0.0)
    t0 = time.perf_counter()

    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()

    try:
        with KeyReader() as keys:
            while True:
                seek_dir = keys.poll_seek()
                if seek_dir != 0:
                    target_idx = idx + seek_dir * step_frames
                    if total_frames > 0:
                        target_idx = max(0, min(total_frames - 1, target_idx))
                    else:
                        target_idx = max(0, target_idx)

                    idx = target_idx
                    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                    stop_audio(audio)
                    audio = start_audio(path, idx / src_fps)

                    t0 = time.perf_counter() - (idx / fps)
                    sys.stdout.write("\x1b[2J")

                exp = int((time.perf_counter() - t0) * fps)
                while idx < exp:
                    if not cap.grab():
                        return
                    idx += 1

                ret, frame = cap.read()
                if not ret:
                    break

                idx += 1
                rendered = frame_to_text(frame, width=width, height=height, charset=charset, color=color)
                sys.stdout.write("\x1b[H" + rendered + "\r\n")
                sys.stdout.flush()

                slp = (t0 + idx * delay) - time.perf_counter()
                if slp > 0:
                    time.sleep(slp)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        stop_audio(audio)
        sys.stdout.write("\x1b[?25h\x1b[0m\r\n")
        sys.stdout.flush()


def build_parser():
    parser = argparse.ArgumentParser(
        prog="ascii_player.py",
        description="Hien thi video MP4, hinh anh (PNG/JPG/JPEG/SVG) va webcam tren terminal.",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument(
        "-4",
        "--mp4",
        metavar="FILE",
        help="Phat file video MP4 tren terminal",
    )
    source_group.add_argument(
        "-p",
        "--image",
        metavar="FILE",
        help="Hien thi hinh anh (png, jpg, jpeg, svg) tren terminal",
    )
    source_group.add_argument(
        "-w",
        "--webcam",
        nargs="?",
        const="0",
        metavar="CAM",
        help="Mo webcam truc tiep tren terminal (mac dinh: 0)",
    )

    charset_group = parser.add_mutually_exclusive_group()
    charset_group.add_argument(
        "-ac",
        "--ascii",
        action="store_true",
        help="Dung bo ky tu ASCII chuan (mac dinh)",
    )
    charset_group.add_argument(
        "-u8",
        "--utf8",
        action="store_true",
        help="Dung bo ky tu UTF-8 do chuyen sac min",
    )

    color_group = parser.add_mutually_exclusive_group()
    color_group.add_argument(
        "-c",
        "--color",
        action="store_true",
        help="Hien thi chu mau (mac dinh)",
    )
    color_group.add_argument(
        "-nc",
        "--no-color",
        action="store_true",
        help="Hien thi khong mau (den trang / mac dinh terminal)",
    )

    parser.add_argument(
        "positional_file",
        nargs="?",
        help="Duong dan file (mac dinh coi la video neu khong dung -4/-p/-w)",
    )
    parser.add_argument(
        "-s",
        "--size",
        default="140",
        metavar="W-H",
        help="Kich thuoc hien thi dang rong-cao (vd: 128-64) hoac chieu rong (vd: 140)",
    )
    parser.add_argument(
        "-f",
        "--fps",
        type=float,
        default=60.0,
        metavar="FPS",
        help="So khung hinh moi giay (mac dinh: 60)",
    )
    parser.add_argument(
        "--seek",
        type=float,
        default=5.0,
        metavar="SEC",
        help="So giay tua lui/toi khi bam mui ten trai/phai (mac dinh: 5.0)",
    )
    parser.add_argument(
        "--bg",
        action="store_true",
        help="Giua tuong thich co cu",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    charset = "utf8" if args.utf8 else "ascii"
    use_color = False if args.no_color else True

    try:
        width, height = parse_size(args.size, frame_shape=None, default_width=140)
        explicit_height = "-" in args.size
        target_h = height if explicit_height else None
    except argparse.ArgumentTypeError as err:
        parser.error(str(err))
        return

    if args.image:
        play_image(
            args.image, width=width, height=target_h, charset=charset, color=use_color
        )
    elif args.webcam is not None:
        play_webcam(
            cam_source=args.webcam,
            width=width,
            height=target_h,
            target_fps=args.fps,
            charset=charset,
            color=use_color,
        )
    elif args.mp4:
        play_video(
            args.mp4,
            width=width,
            height=target_h,
            target_fps=args.fps,
            seek_sec=args.seek,
            charset=charset,
            color=use_color,
        )
    elif args.positional_file:
        ext = os.path.splitext(args.positional_file)[1].lower()
        if ext in {".png", ".jpg", ".jpeg", ".svg"}:
            play_image(
                args.positional_file,
                width=width,
                height=target_h,
                charset=charset,
                color=use_color,
            )
        else:
            play_video(
                args.positional_file,
                width=width,
                height=target_h,
                target_fps=args.fps,
                seek_sec=args.seek,
                charset=charset,
                color=use_color,
            )
    else:
        play_video(
            "video.mp4",
            width=width,
            height=target_h,
            target_fps=args.fps,
            seek_sec=args.seek,
            charset=charset,
            color=use_color,
        )


if __name__ == "__main__":
    main()
