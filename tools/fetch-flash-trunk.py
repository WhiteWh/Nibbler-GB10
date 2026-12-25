#!/usr/bin/env python3
"""Fetches Flash's trunk (every tensor but the routed experts) from the release's checkpoint on Hugging Face.

The experts are 96 % of the weights, and the engine takes them from the hVQ parts (--vq). So this reads each shard's
header, asks for the other tensors' byte ranges only (about 37 GB of 258) and writes them as shards of their own, with
params.json and tekken.json beside them: the folder for --models. Python 3.9 or later, no packages.

usage: fetch-flash-trunk.py --out DIR [--repo mistralai/NemoChonk-Flash-422B-A24B-Preview] [--revision main] [--plan]

--plan shows what would be fetched and writes nothing. A shard that is there in full is kept, so an interrupted run
goes on when it is started again.
"""
import argparse
import json
import re
import struct
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

GAP = 1 << 20      # ranges closer than this are fetched as one
PIECE = 64 << 20   # bytes a request


def get(url, first=None, last=None, tries=6):
    """The bytes first..last (inclusive) of url, or all of it."""
    for n in range(tries):
        try:
            q = urllib.request.Request(url, headers={"User-Agent": "nibbler-fetch-trunk"})
            if first is not None:
                q.add_header("Range", f"bytes={first}-{last}")
            with urllib.request.urlopen(q, timeout=120) as r:
                if first is not None and r.status != 206:
                    raise SystemExit(f"{url}: the server does not serve ranges")
                b = r.read()
            if first is None or len(b) == last - first + 1:
                return b
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code in (401, 403, 404):
                raise SystemExit(f"{url}: {e}")
            if n + 1 == tries:
                raise
        time.sleep(2 ** n)
    raise SystemExit(f"{url}: bytes {first}-{last} came back short")


def header(url):
    n = struct.unpack("<Q", get(url, 0, 7))[0]
    h = json.loads(get(url, 8, 7 + n))
    h.pop("__metadata__", None)
    return h, 8 + n


def shard(url, out, skip, only, plan):
    """Returns (names, bytes) of the shard's kept tensors; writes them to `out` unless plan."""
    head, data = header(url)
    keep = sorted((k for k in head if not skip.search(k) and only.search(k)), key=lambda k: head[k]["data_offsets"][0])
    new, at = {"__metadata__": {"experts": "omitted"}}, 0
    for k in keep:
        a, b = head[k]["data_offsets"]
        new[k] = {"dtype": head[k]["dtype"], "shape": head[k]["shape"], "data_offsets": [at, at + b - a]}
        at += b - a
    text = json.dumps(new, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 8)
    if plan or not keep:
        return keep, at
    size = 8 + len(text) + at
    if out.exists() and out.stat().st_size == size:
        print(f"  {out.name}: there already")
        return keep, at
    # runs of tensors with small gaps between them, in the file's order
    runs = []
    for k in keep:
        a, b = head[k]["data_offsets"]
        if runs and a - runs[-1][1] <= GAP:
            runs[-1][1] = max(runs[-1][1], b)
            runs[-1][2].append((a, b))
        else:
            runs.append([a, b, [(a, b)]])
    part, done, t0 = out.with_name(out.name + ".part"), 0, time.time()
    with open(part, "wb") as f:
        f.write(struct.pack("<Q", len(text)) + text)
        for a, b, parts in runs:
            for p in range(a, b, PIECE):
                e = min(p + PIECE, b)
                buf = get(url, data + p, data + e - 1)
                for x, y in parts:   # without the gaps
                    if x < e and y > p:
                        f.write(buf[max(x, p) - p:min(y, e) - p])
                done += e - p
                print(f"\r  {out.name}: {done / 1e9:.2f} GB, {done / 1e6 / (time.time() - t0 + 1e-9):.0f} MB/s ", end="", flush=True)
    print()
    if part.stat().st_size != size:
        raise SystemExit(f"{part}: {part.stat().st_size} bytes, expected {size}")
    part.replace(out)
    return keep, at


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--repo", default="mistralai/NemoChonk-Flash-422B-A24B-Preview")
    ap.add_argument("--revision", default="main")
    ap.add_argument("--only", default="", help="a regular expression: only the tensors it matches (for tests)")
    ap.add_argument("--plan", action="store_true")
    o = ap.parse_args()
    base = f"https://huggingface.co/{o.repo}/resolve/{o.revision}/"
    index = json.loads(get(base + "consolidated.safetensors.index.json"))
    files = sorted(set(index["weight_map"].values()))
    skip, only = re.compile(r"\.experts\."), re.compile(o.only)
    if not o.plan:
        o.out.mkdir(parents=True, exist_ok=True)
        for name in ("params.json", "tekken.json"):
            (o.out / name).write_bytes(get(base + name))
    total, where = 0, {}
    for i, name in enumerate(files, 1):
        out = f"trunk-{i:05d}-of-{len(files):05d}.safetensors"
        keep, n = shard(base + name, o.out / out, skip, only, o.plan)
        where.update((k, out) for k in keep)
        total += n
        print(f"{name}: {len(keep)} tensors, {n / 1e9:.2f} GB")
    if not o.plan:
        text = json.dumps({"metadata": {"total_size": total, "experts": "omitted"}, "weight_map": where}, indent=1)
        (o.out / "model.safetensors.index.json").write_text(text)
    print(f"{len(where)} tensors, {total / 1e9:.2f} GB" + (" (nothing written)" if o.plan else f" in {o.out}"))


if __name__ == "__main__":
    sys.exit(main())
