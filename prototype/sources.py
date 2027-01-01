"""Build the Sources page data from prototype/sources.json.

python prototype/sources.py          fill in paper details, previews and links
python prototype/sources.py --check  also open every link

To add a paper, add its PubMed id (pmid:123) or PubMed Central id (PMC123), a
topic, a use and a note to sources.json, then run this. Other sources need a
title, by and url too. Needs pdftoppm (Poppler) and Pillow for new previews.
"""

import io
import json
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?retmode=json&db="
CITES = "https://icite.od.nih.gov/api/pubs?fl=pmid,references,cited_by&pmids="
DOCS = "https://github.com/ybbb123/Muscle-recovery-engine/blob/main/"
OPEN = "https://pmc-oa-opendata.s3.amazonaws.com/"
# Only these licences let us store a picture of the page in a public repository.
SHARED = {"CC BY", "CC BY-SA", "CC0"}


def get(url, tries=4, size=-1):
    for i in range(tries):
        try:
            ask = Request(url, headers={"User-Agent": "research-client"})
            with urlopen(ask, timeout=30) as response:
                return response.read(size)
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503) or i == tries - 1:
                raise
            time.sleep(2**i)


def summaries(db, ids):
    found = json.loads(get(f"{NCBI}{db}&id={','.join(ids)}"))["result"]
    return {i: found[i] for i in ids}


def byline(people):
    names = [re.sub(r" [A-Z]+$", "", p["name"]) for p in people]
    return names[0] + " et al." if len(names) > 3 else ", ".join(names)


def paper(source, record):
    """Add what PubMed says about a paper."""
    ids = {a["idtype"]: a["value"] for a in record["articleids"]}
    pmc = ids.get("pmc") or ids.get("pmcid")
    out = {
        **source,
        "title": record["title"].removesuffix("."),
        "by": byline(record["authors"]),
        "year": int(record["pubdate"][:4]),
        "where": record["source"],
        "url": f"https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/"
        if pmc
        else f"https://pubmed.ncbi.nlm.nih.gov/{source['id'][5:]}/",
    }
    if not pmc:
        out["abstract"] = True
    if ids.get("doi"):
        out["doi"] = ids["doi"]
    if "Retracted Publication" in record.get("pubtype", []):
        out["retracted"] = True
    return out, pmc


def files(item):
    """Add the licence, PDF and first page of an open paper."""
    source, pmc = item
    if not pmc:
        return source
    listing = get(f"{OPEN}?list-type=2&prefix={pmc}.").decode()
    versions = [int(v) for v in re.findall(rf"<Key>{pmc}\.(\d+)/", listing)]
    if not versions:
        return source
    name = f"{pmc}.{max(versions)}"
    detail = json.loads(get(f"{OPEN}{name}/{name}.json"))
    licence = detail["license_code"]
    if licence and licence.startswith("CC"):
        source["licence"] = licence
    if detail["is_retracted"]:
        source["retracted"] = True
    if detail.get("pdf_url"):
        source["pdf"] = f"{OPEN}{name}/{name}.pdf"
        if licence in SHARED:
            source["preview"] = f"paper-{pmc}.webp"
            if not (STATIC / source["preview"]).exists():
                preview(source["pdf"], STATIC / source["preview"])
    return source


def citations(ids):
    """Pairs of listed papers where the first cites the second."""
    pairs = set()
    for i in range(0, len(ids), 100):
        for row in json.loads(get(CITES + ",".join(ids[i : i + 100])))["data"]:
            this = str(row["pmid"])
            pairs |= {(this, str(x)) for x in row["references"] or []}
            pairs |= {(str(x), this) for x in row["cited_by"] or []}
    return sorted(
        [f"pmid:{a}", f"pmid:{b}"] for a, b in pairs if a != b and {a, b} <= set(ids)
    )


def mentions(sources):
    """Pairs of one of our results and a source its documents link to."""
    pairs = []
    for own in (s for s in sources if s["topic"] == "ours"):
        path = ROOT.parent / own["url"].removeprefix(DOCS)
        found = path.parent.glob("**/*.md") if path.name == "README.md" else [path]
        text = "\n".join(p.read_text() for p in found).lower()
        for s in sources:
            names = [s.get("doi"), s["url"], s.get("data", ["", None])[1]]
            names += re.findall(r"PMC\d+", s["url"])
            if s["id"].startswith("pmid:"):
                names.append(f"pubmed.ncbi.nlm.nih.gov/{s['id'][5:]}")
            keys = [re.escape(n.lower().rstrip("/")) for n in names if n]
            if s is not own and re.search(rf"(?:{'|'.join(keys)})(?![\w-])", text):
                pairs.append([own["id"], s["id"]])
    return pairs


def preview(url, path):
    from PIL import Image

    with tempfile.TemporaryDirectory() as folder:
        pdf = Path(folder) / "paper.pdf"
        pdf.write_bytes(get(url))
        page = subprocess.run(
            ["pdftoppm", "-f", "1", "-l", "1", "-scale-to-x", "900"]
            + ["-scale-to-y", "-1", "-png", str(pdf)],
            check=True,
            capture_output=True,
        ).stdout
    Image.open(io.BytesIO(page)).convert("RGB").save(path, quality=50, method=6)


def working(url):
    """None when the link opens, otherwise the reason."""
    if url.startswith("https://doi.org/"):
        url = "https://doi.org/api/handles/" + quote(url[16:])
    try:
        get(url, size=1000)
    except OSError as error:
        return str(error)


def main():
    sources = json.loads((ROOT / "sources.json").read_text())
    pubmed = [s["id"][5:] for s in sources if s["id"].startswith("pmid:")]
    central = [s["id"][3:] for s in sources if s["id"].startswith("PMC")]
    records = {f"pmid:{k}": v for k, v in summaries("pubmed", pubmed).items()}
    records |= {f"PMC{k}": v for k, v in summaries("pmc", central).items()}
    filled = [
        paper(s, records[s["id"]]) if s["id"] in records else (s, None) for s in sources
    ]
    with ThreadPoolExecutor(8) as pool:
        out = list(pool.map(files, filled))
        text = json.dumps(out, indent=1, ensure_ascii=False) + "\n"
        (STATIC / "sources.json").write_text(text)
        links = {"cites": citations(pubmed), "uses": mentions(out)}
        rows = [
            f' "{kind}": [\n  ' + ",\n  ".join(map(json.dumps, pairs)) + "\n ]"
            for kind, pairs in links.items()
        ]
        (STATIC / "links.json").write_text("{\n" + ",\n".join(rows) + "\n}\n")
        print(*(f"{len(pairs)} {kind}" for kind, pairs in links.items()))
        previews = sum("preview" in s for s in out)
        print(f"{len(out)} sources, {previews} previews")
        for s in out:
            if s.get("retracted"):
                print("retracted:", s["id"], s["title"])
        if "--check" in sys.argv:
            links = {u for s in out for u in (s["url"], s.get("pdf")) if u}
            links |= {s["data"][1] for s in out if "data" in s}
            links = sorted(links)
            bad = [
                f"{reason}  {url}"
                for url, reason in zip(links, pool.map(working, links), strict=True)
                if reason
            ]
            print(
                f"{len(links) - len(bad)} of {len(links)} links opened", *bad, sep="\n"
            )


if __name__ == "__main__":
    main()
