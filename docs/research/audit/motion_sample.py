"""Guo et al. v2. Directory counts and one linked squat recording, no raw output."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile
import zlib

import numpy as np

BASE = "https://zenodo.org/api/records/18399031/files/"
ARCHIVES = {
    "02_marker_based_data": (654188118, "9e2888719dbe9ded751ed6bc0cca5b3fe6d0bdf8df67e3dcc0e32a0cd488d73d"),
    "03_markerless_data": (485784173, "800af18e5cdc6cf53e1ee6fe56401c27ec0d119ad2784c36294d9e2d0782a198"),
}
PINS = {
    "markers": "94feb812909f48a29bdedcadfc1bb07a6c2c7ec541fd1c65ec6f3f959aea3a5e",
    "front": "48f5d92aeb0988811b5d426c6fdfe5d02c1f80c807db2322df79a031f0aff1e0",
    "side": "e3acb4e05474d5af8fc587a4ff6a029f6b1a6ea280fe95d1c79a98d6a3fd40b3",
}


def read_span(args, archive, file, start, length, pin):
    path = args.root / file
    if args.fetch and not path.exists():
        request = Request(BASE+archive+".zip/content",
                          headers={"Range": f"bytes={start}-{start+length-1}"})
        with urlopen(request, timeout=120) as response:
            data = response.read(length+1)
        if sha256(data).hexdigest() != pin:
            raise ValueError("Review new archive bytes")
        with path.open("xb") as output:
            output.write(data)
    data = path.read_bytes()
    if sha256(data).hexdigest() != pin:
        raise ValueError(f"Changed source {file}")
    return data


def members(args):
    trials = {}
    sample = {}
    for archive, (size, digest) in ARCHIVES.items():
        base = size - 1200000
        tail = read_span(args, archive, archive+".tail", base, size-base, digest)
        with ZipFile(BytesIO(tail)) as z:
            items = [entry for entry in z.infolist() if not entry.is_dir()]
        for entry in items:
            path = Path(entry.filename)
            view = "markers" if path.suffix == ".trc" else path.parent.name
            trials.setdefault(view, set()).add((path.parts[1], path.stem))
            if path.parts[1] == "1" and path.stem == "Squat":
                # header_offset is relative to the isolated directory fragment.
                data = read_span(args, archive, view+".part", base+entry.header_offset,
                                 entry.compress_size+256, PINS[view])
                start = 30 + int.from_bytes(data[26:28],"little") + int.from_bytes(data[28:30],"little")
                obj = zlib.decompress(data[start:start+entry.compress_size], -15)
                if len(obj) != entry.file_size or zlib.crc32(obj) != entry.CRC:
                    raise ValueError("Member integrity failure")
                sample[view] = obj.decode("utf-8-sig").splitlines()
    assert trials["front"] == trials["side"] and trials["markers"] <= trials["front"]
    print("Unique trial keys", {k:len(v) for k,v in trials.items()})
    print("Paired squats", sum(action == "Squat" for _,action in trials["markers"]))
    return sample


def frequency(signal, rate):
    # Broad periodicity check only. No phase or absolute clock alignment inferred.
    power = abs(np.fft.rfft((signal-signal.mean())*np.hanning(len(signal))))
    hz = np.fft.rfftfreq(len(signal), 1/rate)
    band = (hz >= .08) & (hz <= 1)
    return round(hz[band][np.argmax(power[band])]*60, 2)


def inspect(sample):
    markers = sample["markers"]
    assert markers[3].split("\t")[2] == "LASI"
    assert markers[2].split("\t")[:5] == ["120","120","14446","39","m"]
    y = np.array([float(line.split("\t")[3]) for line in markers[5:]])
    print("Marker frames, elapsed seconds, cycles/min", len(y), markers[-1].split("\t")[1],
          frequency(y,120))
    for view in ("front","side"):
        rows = list(csv.DictReader(sample[view]))
        frames = {int(row["frame"]) for row in rows}
        trace = {int(row["frame"]):float(row["y"]) for row in rows
                 if row["keypoint"] == "11" and row["person"] == "0"}
        print(view, "frames, nominal seconds at 30 fps, missing trace frames",
              len(frames), (max(frames)-min(frames))/30, max(frames)+1-len(trace))
        idx = sorted(trace)
        y = np.interp(np.arange(max(frames)+1),idx,[trace[i] for i in idx])
        print("Cycles/min assuming 30 then 60 fps", frequency(y,30),frequency(y,60))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable study checks")
    parser = argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("--fetch",action="store_true")
    inspect(members(parser.parse_args()))
