import cv2
import easyocr
import os
import argparse
from tqdm import tqdm

def extract_matching_frames(video_path, player_name, sample_rate=5):
    reader = easyocr.Reader(['en'], gpu=False)
    cap = cv2.VideoCapture(video_path)

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = int(total_frames / fps)

    os.makedirs("matches_only", exist_ok=True)

    current_second = 0
    saved_count = 0

    print(f"Video duration: {duration} seconds")
    print(f"Sampling every {sample_rate} seconds...\n")

    while current_second < duration:
        cap.set(cv2.CAP_PROP_POS_MSEC, current_second * 1000)
        ret, frame = cap.read()

        if not ret:
            break

        h, w, _ = frame.shape

        # Crop bottom 30% (adjust if needed)
        crop = frame[int(h * 0.7):h, :]

        # Convert to grayscale (faster OCR)
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

        results = reader.readtext(gray)

        detected = False

        for (_, text, _) in results:
            if player_name.lower() in text.lower():
                detected = True
                break

        if detected:
            output_path = f"matches_only/match_{current_second}.jpg"
            cv2.imwrite(output_path, frame)
            saved_count += 1
            print(f"✔ Saved frame at {current_second} sec")

        current_second += sample_rate

    cap.release()
    print(f"\nDone. Total matching frames saved: {saved_count}")

def build_segments_from_saved_frames(sample_rate=5):
    import os

    files = os.listdir("matches_only")
    seconds = []

    for file in files:
        if file.endswith(".jpg"):
            sec = int(file.split("_")[1].split(".")[0])
            seconds.append(sec)

    if not seconds:
        return []

    seconds.sort()

    segments = []
    start = seconds[0]
    prev = seconds[0]

    for sec in seconds[1:]:
        if sec - prev <= sample_rate:
            prev = sec
        else:
            segments.append((start, prev))
            start = sec
            prev = sec

    segments.append((start, prev))

    return segments

def add_buffer_to_segments(segments, pre=15, post=20):
    buffered = []

    for start, end in segments:
        new_start = max(0, start - pre)
        new_end = end + post
        buffered.append((new_start, new_end))

    return buffered

def merge_segments_with_gap(segments, gap_threshold=60):
    if not segments:
        return []

    segments.sort(key=lambda x: x[0])

    merged = []
    current_start, current_end = segments[0]

    for start, end in segments[1:]:
        if start - current_end <= gap_threshold:
            current_end = max(current_end, end)
        else:
            merged.append((current_start, current_end))
            current_start, current_end = start, end

    merged.append((current_start, current_end))

    return merged

def generate_highlights(video_path, segments):
    import subprocess, os

    os.makedirs("highlights", exist_ok=True)

    for i, (start, end) in enumerate(segments):
        output_file = f"highlights/highlight_{i+1}.mp4"

        cmd = [
            "ffmpeg",
            "-y",
            "-ss", str(start),
            "-to", str(end),
            "-i", video_path,
            "-c", "copy",
            output_file
        ]

        subprocess.run(cmd)

    print("\nHighlights generated inside /highlights folder.")

def merge_all_highlights(player_name):
    import os
    import subprocess
    import re

    base_dir = os.path.join("highlights", player_name)

    if not os.path.exists(base_dir):
        print(f"Directory not found: {base_dir}")
        return

    files = [
        f for f in os.listdir(base_dir)
        if f.startswith("highlight_") and f.endswith(".mp4")
    ]

    if not files:
        print("No highlight files found.")
        return

    # Sort numerically
    print(files, "files", base_dir, "base_dir")
    def file_sort_key(name):
        match = re.search(r"highlight_(\d+)\.mp4", name)
        return int(match.group(1)) if match else float("inf")

    files.sort(key=file_sort_key)

    list_file_path = os.path.join(base_dir, "list.txt")

    with open(list_file_path, "w") as f:
        for file in files:
            f.write(f"file '{file}'\n")

    output_path = os.path.join(base_dir, "final_highlight.mp4")

    print(list_file_path, "list_file_path", output_path, "output_path")

    cmd = [
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file_path,
        "-c:v", "libx264",       # safer than copy
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-movflags", "+faststart",
        output_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("FFmpeg Error:")
        print(result.stderr)
        return

    print(f"Final merged highlight created: {output_path}")

def upload_to_drive(player_name):
    import subprocess
    cmd = ["rclone", "copy", f"highlights/{player_name}", f"dugoutdevils:highlights/{player_name}"]
    subprocess.run(cmd)
    print("Uploaded highlights to Google Drive.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video", help="Path to video")
    parser.add_argument("--player", required=True, help="Player name")
    args = parser.parse_args()

    # extract_matching_frames(args.video, args.player, sample_rate=5)
    # segments = build_segments_from_saved_frames(sample_rate=5)
    # buffered = add_buffer_to_segments(segments)
    # merged = merge_segments_with_gap(buffered, gap_threshold=60)
    # print("Final Highlight Segments:", merged)
    # generate_highlights(args.video, merged)
    merge_all_highlights(args.player)
    # upload_to_drive(args.player)