#!/usr/bin/env python3
"""Buat cover reel Kronika Nusantara, sisipkan di akhir video, dan cetak thumb_offset.

Contoh:
  python3 tools/cover/buat_cover.py posts/060 --gambar foto.jpg \
      --judul "Setahun kerja, dibayar opium" --label "Jalur rempah" \
      --warna krem --kredit "Foto: Koleksi Universitas Leiden"

Hasil di folder post: cover.jpg dan reel-cover.mp4 (reel.mp4 tidak diubah).
Isi "video_url" dan "thumb_offset" yang dicetak ke entri post di schedule.json.
Butuh: ffmpeg, pip install playwright, playwright install chromium.
"""
import argparse, html, json, pathlib, subprocess, tempfile
from playwright.sync_api import sync_playwright

GELAP, EMAS, KREM = "#1a1005", "#bfa05a", "#f1e8ce"
PANEL = {"emas": (EMAS, GELAP, GELAP, KREM), "krem": (KREM, GELAP, GELAP, KREM), "gelap": (GELAP, KREM, EMAS, GELAP)}
RAW = "https://raw.githubusercontent.com/kronika-media-stack/kronika-media/main/"

p = argparse.ArgumentParser()
p.add_argument("folder", type=pathlib.Path)
for a in ("gambar", "judul", "label", "kredit"):
    p.add_argument("--" + a, required=True)
p.add_argument("--warna", choices=PANEL, required=True)
a = p.parse_args()
bg, fg, lb, lf = PANEL[a.warna]
e = html.escape
gambar = pathlib.Path(a.gambar).resolve().as_uri()

page_html = f"""<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lora:wght@500&family=Playfair+Display:wght@700;900&display=swap">
<style>
body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:{bg};color:{fg};text-align:center}}
img{{display:block;width:1080px;height:1130px;object-fit:cover}}
.pf{{font-family:'Playfair Display',serif;text-transform:uppercase}}
.lb{{position:absolute;top:1090px;left:0;width:1080px}}
.lb span{{display:inline-block;background:{lb};color:{lf};padding:16px 40px 20px;font-weight:700;font-size:40px;line-height:48px;letter-spacing:.1em}}
.jd{{position:absolute;left:50px;top:1210px;width:980px;height:372px;display:flex;flex-direction:column;justify-content:center}}
h1{{margin:0;font-weight:900;font-size:112px;line-height:1.054;font-variant-numeric:lining-nums;text-wrap:balance}}
.nm{{position:absolute;left:90px;top:1604px;width:900px;border-top:2px solid {fg};padding-top:14px;font-weight:700;font-size:32px;line-height:40px;letter-spacing:.14em}}
.kr{{position:absolute;left:90px;top:1730px;width:900px;font-family:Lora,serif;font-weight:500;font-size:28px;line-height:38px}}
</style>
<img src="{gambar}"><div class="lb pf"><span>{e(a.label)}</span></div>
<div class="jd"><h1 class="pf">{e(a.judul)}</h1></div>
<div class="nm pf">Kronika Nusantara</div><div class="kr">{e(a.kredit)}</div>"""

cover = a.folder / "cover.jpg"
with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
    f = pathlib.Path(t) / "c.html"
    f.write_text(page_html, encoding="utf-8")
    b = pw.chromium.launch()
    g = b.new_page(viewport={"width": 1080, "height": 1920})
    g.goto(f.as_uri())
    g.evaluate("document.fonts.ready")
    if not g.evaluate("[...document.fonts].some(x => x.family.includes('Playfair') && x.status === 'loaded') || document.fonts.check('900 20px \"Playfair Display\"')"):
        raise SystemExit("Huruf Playfair Display tidak termuat. Cek internet atau pasang font-nya.")
    # Judul panjang dikecilkan sampai muat 3 baris
    ukuran = g.evaluate("""() => { const h = document.querySelector('h1'); let s = 112;
        while (s > 72 && (h.offsetHeight > 372 || h.scrollWidth > 980)) h.style.fontSize = --s + 'px';
        return (h.offsetHeight > 372 || h.scrollWidth > 980) ? 0 : s; }""")
    if not ukuran:
        raise SystemExit("Judul terlalu panjang. Ringkas jadi maksimal 6 kata.")
    g.screenshot(path=str(cover), type="jpeg", quality=92)
    b.close()

reel, keluar = a.folder / "reel.mp4", a.folder / "reel-cover.mp4"
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
    "stream=duration", "-of", "json", str(reel)]))
durasi = float(info["streams"][0]["duration"])
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(reel), "-loop", "1", "-framerate", "30", "-t", "0.3", "-i", str(cover),
    "-filter_complex", "[0:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p[a];[1:v]scale=1080:1920:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1[v];[0:a]apad[s]",
    "-map", "[v]", "-map", "[s]", "-t", f"{durasi + 0.3:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "10M", "-bufsize", "20M",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(keluar)])
print(json.dumps({"video_url": RAW + keluar.as_posix(), "thumb_offset": round(durasi * 1000) + 150, "ukuran_judul": ukuran}))
