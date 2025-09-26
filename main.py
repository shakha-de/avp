# pyright: reportAny=false
import argparse
import cv2
import os
import shutil
import subprocess
import sys
import time

from cv2.typing import MatLike

# ASCII characters (dark → light)
ASCII_CHARS = "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. "

# Terminal display preferences for auto-scaling in spawned windows
TARGET_COLUMNS = 200
TARGET_ROWS = 60
KITTY_FONT_SIZE = 8.0
XTERM_FONT_NAME = "Monospace"
XTERM_FONT_SIZE = 8
WINDOWS_CONSOLE_COLS = 200
WINDOWS_CONSOLE_ROWS = 60

def frame_to_ascii(frame: MatLike, new_width: int | None = 80) -> str:
    """
    Convert a video frame to ASCII art.
    """
    # Get terminal size
    cols, rows = shutil.get_terminal_size(fallback=(80, 24))
    height: int = frame.shape[0]
    width: int = frame.shape[1]

    # Adjust width to fit terminal
    if new_width is None or new_width <= 0:
        target_width = max(1, cols - 2)
    else:
        target_width = max(1, min(new_width, cols - 2)) if cols > 2 else max(1, new_width)
    aspect_ratio: float = height / width
    new_height = max(1, int(aspect_ratio * target_width * 0.55))  # 0.55 corrects aspect ratio for text
    if new_height > rows - 2:   # leave margin
        new_height = rows - 2
    new_height = max(1, new_height)

    # Resize frame
    resized = cv2.resize(frame, (target_width, new_height), interpolation=cv2.INTER_LINEAR) if target_width > 0 and new_height > 0 else frame

    # Map pixels to ASCII
    scale = len(ASCII_CHARS) - 1
    indices = (resized.astype(int) * scale) // 255
    ascii_frame = '\n'.join(''.join(ASCII_CHARS[idx] for idx in row) for row in indices)

    return ascii_frame


def play_video(video_path: str, width: int | None = None):
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"Error: Could not open {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    delay = 1 / fps if fps > 0 else 0.03

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Convert to grayscale
            gray:MatLike = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Convert frame → ASCII
            ascii_frame = frame_to_ascii(gray, width)

            # Clear screen & print
            _ = os.system("cls" if os.name == "nt" else "clear")
            print(ascii_frame)

            # Control playback speed
            time.sleep(delay)
    finally:
        cap.release()


def open_terminal_and_play(video_path: str, width: int | None = None):
    """
    Opens a new terminal window and runs the video in it.
    Prefers Kitty when available, otherwise falls back to xterm.
    """
    script_path = os.path.abspath(__file__)
    python_exec = sys.executable
    args = [python_exec, script_path, "--play", "--video-path", video_path]
    if width is not None:
        args.extend(["--width", str(width)])

    env = os.environ.copy()

    if os.name == "nt":  # Windows
        width_arg = f" --width {width}" if width is not None else ""
        command = (
            f"mode con: cols={WINDOWS_CONSOLE_COLS} lines={WINDOWS_CONSOLE_ROWS} && "
            f'"{python_exec}" "{script_path}" --play --video-path "{video_path}"{width_arg}'
        )
        _ = subprocess.Popen(["cmd", "/c", "start", "", "cmd", "/k", command])
        return

    # Unix-like systems: prefer kitty if installed, otherwise use xterm
    if shutil.which("kitty"):
        kitty_cmd = [
            "kitty",
            "--override",
            f"font_size={KITTY_FONT_SIZE}",
            "--override",
            f"initial_window_width={TARGET_COLUMNS}c",
            "--override",
            f"initial_window_height={TARGET_ROWS}c",
            "-e",
            *args,
        ]
        _ = subprocess.Popen(kitty_cmd, env=env)
        return

    # Fallback to xterm(Not as feature-rich as kitty, but widely available)
    if shutil.which("xterm"):
        geometry = f"{TARGET_COLUMNS}x{TARGET_ROWS}"
        xterm_cmd = [
            "xterm",
            "-geometry",
            geometry,
            "-fa",
            XTERM_FONT_NAME,
            "-fs",
            str(XTERM_FONT_SIZE),
            "-e",
            *args,
        ]
        _ = subprocess.Popen(xterm_cmd, env=env)
        return

    print("Error: No supported terminal emulator found. Install kitty or xterm, or run with --play.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Play video as ASCII art")
    _ = parser.add_argument("--video-path", default="/home/user/video.mp4", help="Path to the video file")
    _ = parser.add_argument("--width", type=int, help="Width for ASCII art")
    _ = parser.add_argument("--play", action="store_true", help="Direct play mode")

    args = parser.parse_args()

    if args.play:
        # Direct play mode (called from the new terminal)
        play_video(video_path=args.video_path, width=args.width)
    else:
        # Open a new terminal and play there
        open_terminal_and_play(args.video_path, args.width)
