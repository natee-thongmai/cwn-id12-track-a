"""Generate RoadCount test images (TEST-DATA.md section 7 plus the extra files TEST-PLAN needs).

Usage: python3 make_fixtures.py <out_dir>

Only the image *content* is generated here. The e2e tests upload these buffers under the
file names that TEST-PLAN.md lists (mock-ai reads the counts from the file name), so one
640 x 640 JPEG serves every `cNN_bNN_tNN*.jpg` case. Files are written via .tmp + rename.
5 MB files are never committed: the default output folder is git-ignored (`.local/`).
"""
import json
import os
import sys

from PIL import Image

FILE_MAX = 5 * 1024 * 1024  # 5,242,880 bytes (G2)


def _replace(tmp, path):
    os.replace(tmp, path)


def make_jpeg(path, w=640, h=640, pad_to=None):
    """Real JPEG with a valid SOF header; pad_to appends bytes after EOI to reach an exact size."""
    tmp = path + ".tmp"
    Image.new("RGB", (w, h), (90, 110, 130)).save(tmp, "JPEG", quality=80)
    if pad_to is not None:
        size = os.path.getsize(tmp)
        assert size <= pad_to, (size, pad_to)
        with open(tmp, "ab") as f:
            f.write(b"\0" * (pad_to - size))
    _replace(tmp, path)


def make_png(path, w=640, h=640):
    tmp = path + ".tmp"
    Image.new("RGB", (w, h), (90, 110, 130)).save(tmp, "PNG")
    _replace(tmp, path)


def make_truncated_jpeg(path, src):
    """TC-R4-6: prefix of a real JPEG that keeps ffd8ff but stops before the first SOF marker.

    TEST-PLAN says "first 200 bytes"; with Pillow's encoder the SOF0 segment ends at byte ~177,
    so 200 bytes would still contain the size. The property the TC needs is "has ffd8ff, no SOF",
    so the cut is made just before the SOF marker (recorded in TEST-REPORT.md).
    """
    data = open(src, "rb").read()
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            break
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3):
            break
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + seg_len
    cut = min(i, 200)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data[:cut])
    _replace(tmp, path)
    return cut


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    make_jpeg(f"{out}/jpg_640x640.jpg")
    for w, h in ((640, 319), (640, 320), (640, 321), (319, 640)):
        make_jpeg(f"{out}/jpg_{w}x{h}.jpg", w, h)
    for n, delta in (("lt", -1), ("eq", 0), ("gt", 1)):
        make_jpeg(f"{out}/jpg_size_{n}.jpg", pad_to=FILE_MAX + delta)
    make_png(f"{out}/png_640x640.png")
    make_png(f"{out}/png_640x319.png", 640, 319)
    cut = make_truncated_jpeg(f"{out}/jpg_trunc.jpg", f"{out}/jpg_640x640.jpg")
    Image.new("RGB", (64, 64), (200, 30, 30)).save(f"{out}/anim.gif.tmp", "GIF")
    _replace(f"{out}/anim.gif.tmp", f"{out}/anim.gif")
    with open(f"{out}/fake.jpg.tmp", "wb") as f:  # G2 wrong magic bytes, 1 KB of ASCII
        f.write((b"this is not an image\n" * 49)[:1024])
    _replace(f"{out}/fake.jpg.tmp", f"{out}/fake.jpg")
    with open(f"{out}/notes.txt.tmp", "wb") as f:
        f.write("บันทึกทดสอบ RoadCount\n".encode("utf-8"))
    _replace(f"{out}/notes.txt.tmp", f"{out}/notes.txt")
    sizes = {name: os.path.getsize(os.path.join(out, name)) for name in sorted(os.listdir(out))
             if not name.endswith(".tmp") and name != "manifest.json"}
    for name in ("jpg_640x319.jpg", "jpg_640x320.jpg", "jpg_640x321.jpg", "jpg_319x640.jpg", "png_640x319.png"):
        with Image.open(os.path.join(out, name)) as im:
            sizes[name + ":dims"] = list(im.size)
    sizes["jpg_trunc.jpg:cut"] = cut
    with open(f"{out}/manifest.json.tmp", "w") as f:
        json.dump(sizes, f, indent=1)
    _replace(f"{out}/manifest.json.tmp", f"{out}/manifest.json")
    assert sizes["jpg_size_lt.jpg"] == 5242879 and sizes["jpg_size_eq.jpg"] == 5242880 and sizes["jpg_size_gt.jpg"] == 5242881
    print(json.dumps(sizes))
