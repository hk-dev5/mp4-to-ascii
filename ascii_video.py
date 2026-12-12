import os, shutil, subprocess, sys, time, cv2
if os.name == "nt": os.system("")
ASCII_CHARS = " .:-=+*#%@"

def frame_to_ascii(frame, width=100):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    resized = cv2.resize(gray, (width, max(1, int(width * (h / w) * 0.5))), interpolation=cv2.INTER_AREA)
    scale = (len(ASCII_CHARS) - 1) / 255.0
    return "\n".join("".join(ASCII_CHARS[int(px * scale)] for px in row) for row in resized)

def start_audio(path):
    if not shutil.which("ffplay"): return None
    return subprocess.Popen(["ffplay", "-nodisp", "-vn", "-autoexit", "-loglevel", "error", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def play(path, width=100):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened(): return print("Khong mo duoc file:", path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    delay = 1.0 / fps
    audio = start_audio(path)
    t0, idx = time.perf_counter(), 0
    sys.stdout.write("\033[?25l\033[2J"); sys.stdout.flush()
    try:
        while True:
            exp = int((time.perf_counter() - t0) * fps)
            while idx < exp:
                if not cap.grab(): return
                idx += 1
            ret, frame = cap.read()
            if not ret: break
            idx += 1
            sys.stdout.write("\033[H" + frame_to_ascii(frame, width) + "\n"); sys.stdout.flush()
            slp = (t0 + idx * delay) - time.perf_counter()
            if slp > 0: time.sleep(slp)
    except KeyboardInterrupt: pass
    finally:
        cap.release()
        if audio and audio.poll() is None: audio.terminate(); audio.wait()
        sys.stdout.write("\033[?25h\033[0m\n"); sys.stdout.flush()

if __name__ == "__main__":
    play(sys.argv[1] if len(sys.argv) > 1 else "video.mp4", int(sys.argv[2]) if len(sys.argv) > 2 else 100)
