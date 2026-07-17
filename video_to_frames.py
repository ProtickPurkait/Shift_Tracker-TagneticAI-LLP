#!/usr/bin/env python3
"""Extract frames from a video file and save them as images.

Uses OpenCV to read a video and write out individual frames. Supports three
sampling modes:

  * every frame (default)
  * every Nth frame (--interval)
  * N frames per second (--fps), derived from the video's native frame rate

Examples:
    python video_to_frames.py clip.mp4
    python video_to_frames.py clip.mp4 -o frames --interval 10
    python video_to_frames.py clip.mp4 -o frames --fps 2 --format png
"""

import argparse
import os
import sys

import cv2


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert a video into individual image frames.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("video", help="Path to the input video file.")
    parser.add_argument(
        "-o", "--output", default="frames",
        help="Directory to write frames into (created if missing).",
    )

    sampling = parser.add_mutually_exclusive_group()
    sampling.add_argument(
        "--interval", type=int, metavar="N",
        help="Save one frame every N frames.",
    )
    sampling.add_argument(
        "--fps", type=float, metavar="F",
        help="Save F frames per second, based on the video's native FPS.",
    )

    parser.add_argument(
        "--format", choices=["jpg", "png"], default="jpg",
        help="Output image format.",
    )
    parser.add_argument(
        "--quality", type=int, default=95, metavar="0-100",
        help="JPEG quality (ignored for PNG).",
    )
    parser.add_argument(
        "--prefix", default="frame_",
        help="Filename prefix for saved frames.",
    )
    return parser.parse_args(argv)


def compute_step(mode_interval, mode_fps, native_fps):
    """Return how many frames to advance between saved frames."""
    if mode_interval is not None:
        if mode_interval < 1:
            raise ValueError("--interval must be >= 1")
        return mode_interval
    if mode_fps is not None:
        if mode_fps <= 0:
            raise ValueError("--fps must be > 0")
        if not native_fps or native_fps <= 0:
            raise ValueError(
                "Cannot use --fps: the video's native FPS could not be read."
            )
        return max(1, round(native_fps / mode_fps))
    return 1


def encode_params(fmt, quality):
    if fmt == "jpg":
        quality = max(0, min(100, quality))
        return [cv2.IMWRITE_JPEG_QUALITY, quality]
    return []  # PNG uses defaults


def extract_frames(args):
    if not os.path.isfile(args.video):
        print(f"Error: input file not found: {args.video}", file=sys.stderr)
        return 1

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        print(f"Error: could not open video: {args.video}", file=sys.stderr)
        return 1

    try:
        native_fps = cap.get(cv2.CAP_PROP_FPS)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

        try:
            step = compute_step(args.interval, args.fps, native_fps)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        os.makedirs(args.output, exist_ok=True)
        params = encode_params(args.format, args.quality)

        # Zero-pad filenames wide enough for the whole video.
        pad = max(5, len(str(total)) if total else 5)

        frame_index = 0
        saved = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_index % step == 0:
                name = f"{args.prefix}{saved + 1:0{pad}d}.{args.format}"
                path = os.path.join(args.output, name)
                if not cv2.imwrite(path, frame, params):
                    print(f"Error: failed to write {path}", file=sys.stderr)
                    return 1
                saved += 1
                if total:
                    print(
                        f"\rSaved {saved} frames "
                        f"(read {frame_index + 1}/{total})...",
                        end="", flush=True,
                    )
                else:
                    print(f"\rSaved {saved} frames...", end="", flush=True)
            frame_index += 1

        print()  # end the progress line
        print(
            f"Done. Saved {saved} frame(s) from {frame_index} read "
            f"to '{args.output}' (step={step})."
        )
        return 0
    finally:
        cap.release()


def main(argv=None):
    args = parse_args(argv)
    return extract_frames(args)


if __name__ == "__main__":
    sys.exit(main())
