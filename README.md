# Video to Frames

A small command-line tool that extracts frames from a video file and saves them
as images, using [OpenCV](https://pypi.org/project/opencv-python/).

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python video_to_frames.py <video> [options]
```

### Examples

```bash
# Save every frame into ./frames
python video_to_frames.py clip.mp4

# Save every 10th frame into a custom folder
python video_to_frames.py clip.mp4 -o output --interval 10

# Save 2 frames per second as PNG
python video_to_frames.py clip.mp4 -o output --fps 2 --format png
```

### Options

| Option           | Description                                                        | Default   |
| ---------------- | ------------------------------------------------------------------ | --------- |
| `video`          | Path to the input video file (required).                           | —         |
| `-o, --output`   | Directory to write frames into (created if missing).               | `frames`  |
| `--interval N`   | Save one frame every `N` frames. Mutually exclusive with `--fps`.  | —         |
| `--fps F`        | Save `F` frames per second, based on the video's native FPS.       | —         |
| `--format`       | Output image format: `jpg` or `png`.                               | `jpg`     |
| `--quality`      | JPEG quality, `0`–`100` (ignored for PNG).                         | `95`      |
| `--prefix`       | Filename prefix for saved frames.                                  | `frame_`  |

If neither `--interval` nor `--fps` is given, **every** frame is saved. Frames
are named sequentially, e.g. `frame_00001.jpg`, `frame_00002.jpg`, …
