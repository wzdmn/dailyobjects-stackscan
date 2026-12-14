#!/usr/bin/env python3
"""Verify entry images meet DailyObjects Reimagine rules:
>=3 images, JPEG/PNG/WebP, <=8 MB each. Reports dimensions and sizes."""
import os, sys
from PIL import Image

IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
MAX_MB = 8
OK_FORMATS = {"PNG", "JPEG", "WEBP"}

files = sorted(f for f in os.listdir(IMG_DIR)
               if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
print(f"images found: {len(files)} (need >= 3)")
fail = len(files) < 3
for f in files:
    p = os.path.join(IMG_DIR, f)
    size_mb = os.path.getsize(p) / 1024 / 1024
    with Image.open(p) as im:
        fmt, (w, h) = im.format, im.size
    ok = fmt in OK_FORMATS and size_mb <= MAX_MB and w >= 1600
    fail |= not ok
    print(f"{'PASS' if ok else 'FAIL'}  {f}  {fmt}  {w}x{h}  {size_mb:.2f} MB")
print("RESULT:", "FAIL" if fail else "ALL PASS")
sys.exit(1 if fail else 0)
