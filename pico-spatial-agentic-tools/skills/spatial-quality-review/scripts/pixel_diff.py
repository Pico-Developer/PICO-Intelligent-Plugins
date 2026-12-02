#!/usr/bin/env python3
"""Compare same-named PNG screenshots in two folders (behaviour-parity evidence).

Pure Python (zlib only): no Pillow/numpy needed. Supports 8-bit, non-interlaced
grey / grey+alpha / RGB / RGBA PNGs, which is what device and emulator captures produce.

Usage:
  python3 -I pixel_diff.py <baseline_dir_or_png> <candidate_dir_or_png> [--threshold 24] [--json]

For each pair prints: mean absolute difference (0-255, max over channels), number of pixels whose
difference exceeds the threshold, and their bounding box. Exit 1 if any pair differs in size or
has more than --max-pixels pixels over the threshold (default 50).
"""

import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

CHANNELS = {0: 1, 2: 3, 4: 2, 6: 4}


def read_png(path: Path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: not a PNG")
    pos, idat, w = 8, [], None
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos : pos + 8])
        body = data[pos + 8 : pos + 8 + ln]
        pos += 12 + ln
        if typ == b"IHDR":
            w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if depth != 8 or ctype not in CHANNELS or interlace:
                raise ValueError(
                    f"{path}: unsupported PNG (depth {depth}, type {ctype}, interlace {interlace})"
                )
        elif typ == b"IDAT":
            idat.append(body)
        elif typ == b"IEND":
            break
    if w is None or w <= 0 or h <= 0 or w * h > 32_000_000:
        raise ValueError("invalid or oversized PNG dimensions")
    ch = CHANNELS[ctype]
    decoder = zlib.decompressobj()
    expected = h * (w * ch + 1)
    raw = decoder.decompress(b"".join(idat), expected + 1)
    if len(raw) != expected or not decoder.eof:
        raise ValueError("invalid PNG decompressed length")
    stride = w * ch
    rows, prev = [], bytearray(stride)
    for y in range(h):
        f = raw[y * (stride + 1)]
        if f not in range(5):
            raise ValueError("unsupported PNG row filter")
        line = bytearray(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)])
        if f == 1:
            for i in range(ch, stride):
                line[i] = (line[i] + line[i - ch]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                line[i] = (line[i] + ((line[i - ch] if i >= ch else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                b = prev[i]
                c = prev[i - ch] if i >= ch else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line))
        prev = line
    return w, h, ch, rows


def compare(a: Path, b: Path, thr: int):
    wa, ha, ca, ra = read_png(a)
    wb, hb, cb, rb = read_png(b)
    if (wa, ha) != (wb, hb):
        return {"pair": a.name, "error": f"size {wa}x{ha} vs {wb}x{hb}"}
    if ca != cb:
        return {
            "pair": a.name,
            "error": "different channel formats; normalize captures before comparison",
        }
    colour = ca
    total, over = 0, 0
    x0 = y0 = 10**9
    x1 = y1 = -1
    for y in range(ha):
        la, lb = ra[y], rb[y]
        if la == lb:
            continue
        for x in range(wa):
            pa, pb = x * ca, x * cb
            d = max(abs(la[pa + k] - lb[pb + k]) for k in range(colour))
            if d:
                total += d
                if d > thr:
                    over += 1
                    x0 = min(x0, x)
                    y0 = min(y0, y)
                    x1 = max(x1, x)
                    y1 = max(y1, y)
    return {
        "pair": a.name,
        "mean": round(total / (wa * ha), 4),
        "over": over,
        "bbox": [x0, y0, x1, y1] if over else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("baseline")
    ap.add_argument("candidate")
    ap.add_argument("--threshold", type=int, default=24)
    ap.add_argument("--max-pixels", type=int, default=50)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    base, cand = Path(a.baseline), Path(a.candidate)
    missing = []
    if a.threshold < 0 or a.threshold > 255 or a.max_pixels < 0:
        ap.error("invalid comparison tolerance")
    if base.is_file():
        pairs = [(base, cand)]
    else:
        pairs = [(p, cand / p.name) for p in sorted(base.glob("*.png")) if (cand / p.name).exists()]
        missing = [p.name for p in sorted(base.glob("*.png")) if not (cand / p.name).exists()]
        if missing:
            print("missing in candidate:", ", ".join(missing), file=sys.stderr)
    if not pairs:
        print("no pairs to compare", file=sys.stderr)
        return 2
    results = [{"pair": name, "error": "missing candidate"} for name in missing]
    for x, y in pairs:
        try:
            results.append(compare(x, y, a.threshold))
        except (OSError, ValueError, KeyError, IndexError, struct.error, zlib.error) as exc:
            results.append({"pair": x.name, "error": str(exc)})
    bad = [r for r in results if "error" in r or r["over"] > a.max_pixels]
    if a.json:
        print(json.dumps({"threshold": a.threshold, "results": results, "pass": not bad}, indent=1))
    else:
        for r in results:
            print(
                f"{r['pair']}: "
                + (
                    r["error"]
                    if "error" in r
                    else f"mean={r['mean']} over{a.threshold}={r['over']} bbox={r['bbox']}"
                )
            )
        print("PASS" if not bad else f"FAIL ({len(bad)} pair(s))")
    return 1 if bad else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
