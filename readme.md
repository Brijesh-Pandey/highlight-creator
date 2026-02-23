Cricket highlights generator (by player name)

This script scans a match video for the on-screen player name using OCR,
captures matching frames, groups nearby detections into segments, adds a
buffer, and cuts highlight clips with ffmpeg.

Requirements
- Python 3.10+
- ffmpeg installed and available on PATH

Setup
1) Create and activate a Python virtual environment.
2) Install dependencies:
   pip install -r requirements.txt
3) Create these directories:
   /input
   /matches_only
   /highlights

Inputs and outputs
- /input holds the source video (mp4).
- /matches_only stores sampled frames where the player name is detected.
- /highlights is created with highlight_#.mp4 clips.

Run
python extract_frames_with_name.py input/yourvideo.mp4 --player "player name"

How it works (defaults)
- Samples one frame every 5 seconds.
- OCR checks the bottom 30% of each sampled frame.
- Adjacent detections are grouped into segments.
- Adds a 15s pre-buffer and 20s post-buffer.
- Merges segments within 60s of each other.

Notes
- You can tune thresholds inside `extract_frames_with_name.py` if OCR misses
  names or if highlights are too short/long.