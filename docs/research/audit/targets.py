"""Fetch only the fourteen credited BodyParts3D atlas meshes for a smaller reproduction."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen
from zipfile import ZipFile, ZIP_DEFLATED

URL = "https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/isa_BP3D_4.0_obj_99.zip"
DIRECTORY = 142493514
SIZE = 142717267


def fetch(start, stop):
    span = f"{start}-{stop-1}"
    request = Request(URL, headers={"Range": "bytes=" + span})
    with urlopen(request, timeout=180) as response:
        if response.status != 206 or response.headers["Content-Range"] != f"bytes {span}/{SIZE}":
            raise ValueError("Unexpected archive range")
        data = response.read(stop-start+1)
        if len(data) != stop-start:
            raise ValueError("Incomplete range")
        return data


def collect(folder):
    pins = json.loads(Path(__file__).with_name("meshes.json").read_text())
    directory = fetch(DIRECTORY, SIZE)
    if sha256(directory).hexdigest() != "a33ceff97f81f81b1dd7aeacf7a47136c6e40ca660b9e983c8c5e3eef9fa72d2":
        raise ValueError("Review changed archive")
    # Offsets returned for the isolated directory are relative to its first byte.
    with ZipFile(BytesIO(directory)) as archive:
        members = [archive.getinfo(f"isa_BP3D_4.0_obj_99/{key}.obj") for key in pins]
    data = {}
    for entry in members:
        offset = DIRECTORY + entry.header_offset
        # Read one local ZIP header and compressed member. No file extraction.
        raw = fetch(offset, offset + entry.compress_size + 257)
        if raw[:4] != b"PK\x03\x04" or entry.compress_type != ZIP_DEFLATED:
            raise ValueError("Unexpected ZIP member")
        import zlib
        start = 30 + int.from_bytes(raw[26:28],"little") + int.from_bytes(raw[28:30],"little")
        obj = zlib.decompress(raw[start:start+entry.compress_size], -15)
        if sha256(obj).hexdigest() != pins[Path(entry.filename).stem]:
            raise ValueError("Review changed target")
        data[entry.filename] = obj
    with ZipFile(folder / "selected.zip", "x", compression=ZIP_DEFLATED) as out:
        for name, obj in data.items():
            out.writestr(name,obj)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
