#!/usr/bin/env python3
"""
crop-scans.py — Autocrop whitespace from Abbondanza recipe scan images.
Uses row/column average brightness + dark-pixel density to find true content.
Overwrites files in-place in images-sm/. Originals in images/ are untouched.
"""

import pathlib
import sys
from PIL import Image, ImageOps
import numpy as np

IMG_DIR = pathlib.Path('/home/marcus/.openclaw/workspace/projects/abbondanza/images-sm')
PADDING  = 20    # px of padding to keep around content
QUALITY  = 95

# A row/col is "content" if its average brightness is below AVG_THRESH,
# or more than DARK_PCT of its pixels are below DARK_THRESH (actual ink).
AVG_THRESH  = 252    # rows with avg > this are candidates for blank
DARK_THRESH = 200    # pixel value considered "ink"
DARK_PCT    = 0.005  # fraction of dark pixels needed to call a row/col "content"
MIN_SAVE    = 0.03   # skip if we'd save less than 3% of total pixels

def find_content_bbox(gray, padding):
    h, w = gray.shape
    fgray = gray.astype(float)

    row_avgs  = fgray.mean(axis=1)
    row_dark  = (gray < DARK_THRESH).sum(axis=1) / w
    row_ok    = (row_avgs < AVG_THRESH) | (row_dark > DARK_PCT)

    col_avgs  = fgray.mean(axis=0)
    col_dark  = (gray < DARK_THRESH).sum(axis=0) / h
    col_ok    = (col_avgs < AVG_THRESH) | (col_dark > DARK_PCT)

    if not row_ok.any() or not col_ok.any():
        return None

    row_idx = np.where(row_ok)[0]
    col_idx = np.where(col_ok)[0]

    top    = max(0,     int(row_idx[0])  - padding)
    bottom = min(h,     int(row_idx[-1]) + padding + 1)
    left   = max(0,     int(col_idx[0])  - padding)
    right  = min(w,     int(col_idx[-1]) + padding + 1)

    return left, top, right, bottom


files = sorted(IMG_DIR.glob('*.jpg')) + sorted(IMG_DIR.glob('*.JPG'))
print(f'Found {len(files)} images to process\n', flush=True)

cropped_count = 0
skipped_count = 0
errors        = []

for i, fpath in enumerate(files, 1):
    try:
        img = Image.open(fpath)
        orig_w, orig_h = img.size

        gray = np.array(ImageOps.grayscale(img))
        bbox = find_content_bbox(gray, PADDING)

        if bbox is None:
            print(f'  [{i:03d}] SKIP (blank)  {fpath.name}', flush=True)
            skipped_count += 1
            continue

        left, top, right, bottom = bbox
        crop_w = right - left
        crop_h = bottom - top

        save_frac = 1.0 - (crop_w * crop_h) / (orig_w * orig_h)
        if save_frac < MIN_SAVE:
            print(f'  [{i:03d}] SKIP (tight)  {fpath.name}  {orig_w}x{orig_h} '
                  f'(would save only {save_frac*100:.1f}%)', flush=True)
            skipped_count += 1
            continue

        cropped = img.crop((left, top, right, bottom))

        exif = img.info.get('exif', b'')
        save_kwargs = dict(quality=QUALITY, subsampling=0, optimize=True)
        if exif:
            save_kwargs['exif'] = exif

        cropped.save(fpath, 'JPEG', **save_kwargs)
        cropped_count += 1

        rem_w = orig_w - crop_w
        rem_h = orig_h - crop_h
        print(
            f'  [{i:03d}] CROP  {fpath.name}  '
            f'{orig_w}x{orig_h} → {crop_w}x{crop_h}  '
            f'(-{rem_w}W/-{rem_h}H, saved {save_frac*100:.0f}%)',
            flush=True
        )

    except Exception as e:
        errors.append((fpath.name, str(e)))
        print(f'  [{i:03d}] ERROR {fpath.name}: {e}', file=sys.stderr, flush=True)

print(f'\n━━━ Done ━━━')
print(f'  Cropped:  {cropped_count}')
print(f'  Skipped:  {skipped_count}')
print(f'  Errors:   {len(errors)}')
if errors:
    for name, msg in errors:
        print(f'    ✗ {name}: {msg}')
