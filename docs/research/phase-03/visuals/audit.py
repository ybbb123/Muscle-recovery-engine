"""Audit the pinned Tenset media against the manifest and motion data.

Run from the visuals directory with a clean external checkout named tenset.
Needs Python 3.12, Pillow and FFmpeg with ffprobe. Does not fetch anything.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from PIL import Image

ROOT = Path("tenset")
PUBLIC = ROOT / "public"
BUILD = Path("build")
MANIFEST = json.loads((PUBLIC / "media/manifest.json").read_text())


def read_by_id(directory):
    records = {}
    for file in sorted((ROOT / directory).glob("*.json")):
        record = json.loads(file.read_text(encoding="utf-8"))
        if record["id"] in records:
            raise ValueError(f"Repeated ID in {file}")
        records[record["id"]] = record
    return records


RECORDS = read_by_id("data/exercises")
BAKED = read_by_id("src/features/figure/motion/baked")
LOOPS = {int(i): entry for i, entry in MANIFEST.items() if entry.get("loop")}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def audit(idx):
    entry, record, motion = LOOPS[idx], RECORDS[idx], BAKED[idx]["motion"]
    movie, poster = (PUBLIC / entry[k] for k in ("loop", "poster"))
    with Image.open(poster) as img:
        img.load()
        size = img.size
    streams = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", movie
    ]))["streams"]
    if len(streams) != 1:
        raise ValueError(f"Unexpected number of streams for {idx}")
    s = streams[0]
    # Force full decoding. Distinct luma samples flag wholly static files.
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-threads", "1", "-i", movie,
        "-filter_threads", "1", "-vf", "scale=48:48", "-pix_fmt", "gray",
        "-fps_mode", "passthrough", "-f", "rawvideo", "-"
    ])
    area = 48**2
    frames, remainder = divmod(len(data), area)
    unique = len({data[n:n+area] for n in range(0, len(data), area)})
    issues = []
    if remainder or not (frames == entry["frames"] == int(s["nb_frames"]) == motion["frames"]):
        issues.append("frame count")
    if max(abs(float(s["duration"]) - x) for x in [entry["duration"], motion["duration"]]) > .001:
        issues.append("duration")
    if unique < 2:
        issues.append("static")
    return dict(id=idx, name=record["name"], slug=record["slug"], family=record["family"],
                equipment=record["equipment"], groups=record["groups"], loop=entry["loop"],
                poster=entry["poster"], sha256=digest(movie), poster_sha256=digest(poster),
                bytes=movie.stat().st_size, poster_size=size, frames=frames, unique_samples=unique,
                duration=s["duration"], fps=s["avg_frame_rate"], width=s["width"],
                height=s["height"], codec=s["codec_name"], issues=issues)


if __name__ == "__main__":
    BUILD.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        rows = list(pool.map(audit, sorted(LOOPS)))
    (BUILD / "audit.json").write_text(json.dumps(rows, indent=2)+"\n")
    print("Missing loops", [r["name"] for i,r in RECORDS.items() if i not in LOOPS])
    print("Unlinked loops", sorted(set((PUBLIC / "media/loops").glob("*.mp4")) -
                                   {PUBLIC / row["loop"] for row in rows}))
    print("Technical flags", [(r["id"], r["issues"]) for r in rows if r["issues"]])
    print("Video formats", Counter((r["width"], r["height"], r["codec"], r["fps"]) for r in rows))
    hashes = Counter(r["sha256"] for r in rows)
    print("Repeated files", [[r["id"] for r in rows if r["sha256"] == h]
                              for h, n in hashes.items() if n > 1])
    print("Distinct clips, records, videos, motions", len(hashes), len(RECORDS), len(rows), len(BAKED))
    print("Total decoded frames, bytes", sum(r["frames"] for r in rows), sum(r["bytes"] for r in rows))
