# avp

ASCII Video Player

## Description

`avp` is a command-line tool that plays videos in the terminal as ASCII art. It converts each frame of the video to grayscale and maps pixel intensities to ASCII characters, creating a retro, text-based video experience.

## Features

- Plays videos as ASCII art in the terminal.
- Automatically adjusts the ASCII art size to fit the terminal window.
- Supports custom width for the ASCII art.
- Opens a new terminal window for playback to avoid cluttering the current session.
- Compatible with various terminal emulators (Kitty, xterm, Windows Console).

## Installation

### Prerequisites

- Python 3.13 or higher
- OpenCV (installed via pip)

### Install

Clone the repository:

```bash
git clone https://github.com/yourusername/avp.git
cd avp
```

Install dependencies:

```bash
pip install -e .
```

Or using uv (if you have it):

```bash
uv sync
```

## Usage

Run the script with a video file:

```bash
python main.py --video-path /path/to/your/video.mp4
```

### Options

- `--video-path PATH`: Path to the video file (default: `/home/shakha/Downloads/ascii.mp4`)
- `--width INT`: Width of the ASCII art in characters (optional, auto-scales if not provided)

### Examples

Play the default video:

```bash
python main.py
```

Play a specific video with custom width:

```bash
python main.py --video-path myvideo.mp4 --width 120
```

## How it Works

1. The script opens a new terminal window.
2. In the new window, it reads the video frame by frame using OpenCV.
3. Each frame is converted to grayscale.
4. Pixels are mapped to ASCII characters based on intensity.
5. The ASCII art is printed to the terminal, clearing the screen between frames to simulate playback.

## Supported Platforms

- Linux (with Kitty or xterm)
- Windows (Command Prompt)
- macOS (with xterm or compatible terminals)

## License

See LICENSE file.

## Contributing

Feel free to open issues or pull requests.