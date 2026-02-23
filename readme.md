Create a python virtual environment
To Install -> pip install -r requirements.txt

Create these directories
/input
/highlights
/matches_only

input directory will have a video (mp4) format
matches_only directory will contain frames of player match
highlights will be created under the directory and these highlights will be in mp4 format


To run this project, run the following command:

python extract_frames_with_name.py input/yourvideo.mp4 --player "player name"