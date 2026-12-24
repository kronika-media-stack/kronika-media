#!/usr/bin/env python3
"""QC otomatis Short/Reel Kronika. Pakai: python3 qc_short.py video.mp4 [--long]
Butuh ffmpeg + numpy + pillow. Batas dari data kanal 24 Des 2026 (lihat 00-SISTEM-KRONIKA.md)."""
import json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image

def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    return r.stdout + r.stderr

f = sys.argv[1]; long = "--long" in sys.argv
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f],
                              capture_output=True, text=True, check=True).stdout)
v = next(s for s in p["streams"] if s["codec_type"] == "video")
dur = float(p["format"]["duration"]); mb = os.path.getsize(f) / 1e6
hasil = []
def cek(nama, ok, nilai, wajib=True):
    hasil.append(ok or not wajib)
    print(("LOLOS " if ok else "GAGAL " if wajib else "CEK   ") + f"{nama}: {nilai}")

cek("Ukuran layar", (v["width"], v["height"]) == ((1920, 1080) if long else (1080, 1920)), f'{v["width"]}x{v["height"]}')
if not long:
    cek("Durasi 15-22 dtk", 15 <= dur <= 22.5, f"{dur:.1f} dtk")
    cek("File <= 9,5 MB (batas upload Chrome 10 MB)", mb <= 9.5, f"{mb:.1f} MB")
if any(s["codec_type"] == "audio" for s in p["streams"]):
    a = sh("ffmpeg", "-hide_banner", "-i", f, "-af", "loudnorm=print_format=summary", "-vn", "-f", "null", "-")
    lufs = float(re.search(r"Input Integrated:\s+(-?[\d.]+|-inf)", a).group(1))
    cek("Loudness -14 LUFS (+-1,5)", abs(lufs + 14) <= 1.5, f"{lufs} LUFS")
    s = sh("ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=n=-40dB:d=0.4", "-vn", "-f", "null", "-")
    m = re.search(r"silence_start: (-?[\d.]+)", s)
    cek("Suara langsung bunyi (<0,3 dtk)", not (m and float(m.group(1)) < 0.05), "ada hening di awal" if m and float(m.group(1)) < 0.05 else "ya")
else:
    cek("Ada audio", False, "tidak ada")
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "fps=5,scale=90:160" if not long else "fps=5,scale=160:90", d + "/%05d.png"], check=True)
    fr = [np.asarray(Image.open(os.path.join(d, n)).convert("L"), float) for n in sorted(os.listdir(d))]
cek("Frame pertama tidak gelap/putih kosong", 25 < fr[0].mean() < 235 and fr[0].std() > 20, f"terang {fr[0].mean():.0f}, kontras {fr[0].std():.0f}")
diff = [np.abs(b - a).mean() for a, b in zip(fr, fr[1:])]
diam = maks = 0
for x in diff:
    diam = diam + 1 if x < 0.6 else 0
    maks = max(maks, diam)
cek("Tidak ada layar benar-benar diam > 2 dtk", maks / 5 <= 2, f"terlama {maks/5:.1f} dtk")
if not long:
    c = np.corrcoef(fr[0].ravel(), fr[-1].ravel())[0, 1]
    cek("Loop visual (frame akhir mirip awal)", c > 0.6, f"kemiripan {c:.2f}", wajib=False)
print("\nMANUAL: baris pertama = nasib manusia/angka? | twist di >=60%? | fakta ada halaman sumbernya? | label Ilustrasi AI? | VO didengar manusia?")
sys.exit(0 if all(hasil) else 1)
