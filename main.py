"""Entry program: hand in the sheet of stills from video.mp4.

Copies keyframes.jpg (the 8-still sheet made from video.mp4 with the
kit's exact ffmpeg commands) to /output/entry.png and prints its path.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "keyframes.jpg")
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

if not os.path.isfile(SRC):
    raise SystemExit("keyframes.jpg missing from the repository")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
shutil.copyfile(SRC, OUT)
print(OUT)
