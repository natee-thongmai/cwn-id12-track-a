"""Turn the Playwright videos of one e2e round into GIF evidence (TEST-PLAN.md section 2, EX-5).

Usage: python3 make_gifs.py <video_dir> <gif_dir> [TC-ID ...]

Each <video_dir>/<TC-ID>.webm (+ .json with the test result) becomes <gif_dir>/<TC-ID>.gif:
width 960 px · 10 fps (every frame 100 ms, each frame carries a running clock so none are merged)
· <= 3 MB (palette is reduced, then the oldest part of a very long run is cut, until it fits;
the cut is printed and stored in <gif_dir>/gif-manifest.json). The last 1.5 s shows the verdict.
ffmpeg: $FFMPEG, else `ffmpeg` on PATH, else Playwright's bundled /ms-playwright/ffmpeg-*/ffmpeg-linux
(decodes VP8 and writes PNG frames). Output goes through .tmp + rename.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

MAX_BYTES = 3 * 1024 * 1024
FPS = 10
WIDTH = 960
NOISE = 10  # luma difference treated as compression noise
KEYFRAME = 20  # full refresh every 2 s so no stale pixels survive
FONT_PATHS = ["/usr/share/fonts/truetype/tlwg/Garuda.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def ffmpeg_bin():
    if os.environ.get("FFMPEG"):
        return os.environ["FFMPEG"]
    found = shutil.which("ffmpeg")
    if found:
        return found
    cands = sorted(glob.glob("/ms-playwright/ffmpeg-*/ffmpeg-linux"))
    if cands:
        return cands[-1]
    raise SystemExit("ffmpeg not found (set FFMPEG)")


def font(size):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def extract(webm, outdir):
    subprocess.run([ffmpeg_bin(), "-v", "error", "-y", "-i", webm, "-r", str(FPS),
                    "-vf", f"scale={WIDTH}:-2", os.path.join(outdir, "f%05d.png")], check=True)
    return sorted(glob.glob(os.path.join(outdir, "f*.png")))


def caption(im, tc, t, f_small):
    d = ImageDraw.Draw(im)
    label = f"{tc}  t={t:5.1f}s"
    w = int(d.textlength(label, font=f_small)) + 12
    d.rectangle([im.width - w, im.height - 22, im.width, im.height], fill=(15, 23, 42))
    d.text((im.width - w + 6, im.height - 21), label, font=f_small, fill=(251, 191, 36))
    return im


def end_card(size, tc, meta):
    status = meta.get("status") or "unknown"
    passed = status == "passed"
    im = Image.new("RGB", size, (15, 23, 42))
    d = ImageDraw.Draw(im)
    d.text((30, 40), tc, font=font(40), fill=(251, 191, 36))
    d.text((30, 110), ("ผล: ผ่าน" if passed else "ผล: ไม่ผ่าน") + f"  ({status})", font=font(34),
           fill=(74, 222, 128) if passed else (248, 113, 113))
    d.text((30, 170), meta.get("title", "")[:80], font=font(18), fill=(226, 232, 240))
    err = (meta.get("error") or "").replace("\x1b", "")
    y = 210
    for line in [ln for ln in err.splitlines() if ln.strip()][:12]:
        d.text((30, y), line[:110], font=font(15), fill=(203, 213, 225))
        y += 22
    return im


def build(frames, tc, meta, colors):
    f_small = font(15)
    imgs, prev = [], None
    for k, p in enumerate(frames):
        cur = Image.open(p).convert("RGB")
        if prev is not None and k % KEYFRAME:  # keep the previous pixels where only video-codec noise changed
            mask = ImageChops.difference(prev, cur).convert("L").point(lambda v: 255 if v > NOISE else 0)
            mask = mask.filter(ImageFilter.MaxFilter(5))
            cur = Image.composite(cur, prev, mask)
        prev = cur
        imgs.append(cur)
    imgs = [caption(im.copy(), tc, i / FPS, f_small) for i, im in enumerate(imgs)]
    card = end_card(imgs[0].size, tc, meta)
    for k in range(15):
        c = card.copy()
        imgs.append(caption(c, tc, (len(frames) + k) / FPS, f_small))
    # one shared palette (sampled frames + verdict card) -> small inter-frame deltas
    sample = [imgs[i] for i in range(0, len(imgs), max(1, len(imgs) // 12))][:12] + [card]
    strip = Image.new("RGB", (WIDTH, sum(s.height for s in sample)))
    y = 0
    for s in sample:
        strip.paste(s, (0, y))
        y += s.height
    pal = strip.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    return [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in imgs]


def convert(job):
    webm, gif_dir = job
    tc = os.path.splitext(os.path.basename(webm))[0]
    meta_path = webm[:-5] + ".json"
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    out = os.path.join(gif_dir, tc + ".gif")
    with tempfile.TemporaryDirectory() as td:
        frames = extract(webm, td)
        if not frames:
            return {"id": tc, "error": "no frames"}
        cut = 0
        for colors in (128, 64, 32, 16, 16, 16, 16):
            pal_frames = build(frames[cut:], tc, meta, colors)
            tmp = out + ".tmp"
            pal_frames[0].save(tmp, "GIF", save_all=True, append_images=pal_frames[1:], duration=1000 // FPS,
                               loop=0, optimize=False, disposal=1)
            size = os.path.getsize(tmp)
            if size <= MAX_BYTES:
                os.replace(tmp, out)
                with Image.open(out) as g:
                    n = g.n_frames
                    w = g.width
                return {"id": tc, "bytes": size, "frames": n, "width": w, "colors": colors,
                        "seconds": n / FPS, "cut_head_s": cut / FPS, "status": meta.get("status")}
            os.remove(tmp)
            if colors == 16:  # still too big: drop the oldest 25 % of the frames (setup part)
                cut += max(1, (len(frames) - cut) // 4)
        return {"id": tc, "error": "could not fit 3 MB"}


def main():
    video_dir, gif_dir = sys.argv[1], sys.argv[2]
    only = set(sys.argv[3:])
    os.makedirs(gif_dir, exist_ok=True)
    jobs = [(w, gif_dir) for w in sorted(glob.glob(os.path.join(video_dir, "TC-*.webm")))
            if not only or os.path.basename(w)[:-5] in only]
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as ex:
        results = list(ex.map(convert, jobs))
    man_path = os.environ.get("GIF_MANIFEST") or os.path.join(gif_dir, "gif-manifest.json")
    manifest = json.load(open(man_path)) if os.path.exists(man_path) else {}
    for r in results:
        manifest[r["id"]] = r
        print(json.dumps(r, ensure_ascii=False))
    with open(man_path + ".tmp", "w") as f:
        json.dump(dict(sorted(manifest.items())), f, indent=1, ensure_ascii=False)
    os.replace(man_path + ".tmp", man_path)


if __name__ == "__main__":
    main()
