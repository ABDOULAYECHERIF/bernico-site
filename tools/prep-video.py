# -*- coding: utf-8 -*-
"""Cut the web-size model films from the client originals.

    python tools/prep-video.py

Reads _originals/boat-images (git-ignored) and writes assets/models/<slug>/
film.mp4 plus a poster frame. Like prep-photos.py, this file is the record of
which original each published film came from.

H.264 high profile, faststart, no audio (the pages play these muted on hover),
capped at 1280 px wide. The poster is pulled from the frame named below.
"""
import os, subprocess, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "_originals", "boat-images")
OUT = os.path.join(ROOT, "assets", "models")

FFMPEG = (os.environ.get("FFMPEG")
          or r"C:\Users\Mido\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")

# (slug, original under _originals/boat-images, poster timestamp, crf)
# Water spray is expensive to encode: the VC35 clip needs a higher crf than the
# Leverage one to land at a sane weight for a background loop.
JOBS = [
    ("vc35", "Leisure/VC 35/VC35 speed (1).mov", "00:00:04.0", 30),
]

# Not published: Leisure/43 leverage/08a7e800-....MP4 — an 8-second phone clip,
# shot vertically at 848x480, of the boat tied up at a pontoon. The film block
# is full-width and landscape; this would be a letterboxed strip of a moored
# boat. Ask the yard for a landscape clip of the Leverage running instead.


def run(args):
    r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y"] + args)
    if r.returncode:
        sys.exit("ffmpeg failed: " + " ".join(args))


def main():
    if not os.path.exists(FFMPEG):
        sys.exit("ffmpeg not found — set FFMPEG=<path to ffmpeg.exe>")
    for slug, rel, poster_at, crf in JOBS:
        src = os.path.join(SRC, *rel.split("/"))
        if not os.path.exists(src):
            print("skip  " + slug + " (original missing)")
            continue
        d = os.path.join(OUT, slug)
        os.makedirs(d, exist_ok=True)
        mp4 = os.path.join(d, "film.mp4")
        jpg = os.path.join(d, "film.jpg")

        run(["-i", src, "-an",
             "-vf", "scale='min(1280,iw)':-2",
             "-c:v", "libx264", "-profile:v", "high", "-preset", "slow",
             "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart",
             mp4])
        run(["-ss", poster_at, "-i", src, "-frames:v", "1",
             "-vf", "scale='min(1600,iw)':-2", "-q:v", "3", jpg])

        print("write %-14s %6.1f MB -> %5.1f MB  + poster"
              % (slug + "/film.mp4", os.path.getsize(src) / 1e6, os.path.getsize(mp4) / 1e6))


if __name__ == "__main__":
    main()
