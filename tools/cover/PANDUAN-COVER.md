# Panduan cover reel @kronika.nusantara (untuk Claude Code)

Setiap reel wajib punya cover JPG terpisah, 1080 x 1920. Jangan memakai frame video sebagai cover.

## Tata letak (piksel)
- Foto arsip: x 0-1080, y 0-1130. Satu objek besar, pusat objek di sekitar y 685.
- Label seri: kotak tanpa sudut bulat, di tengah, mulai y 1090. Playfair Display 700, 40 px, kapital, jarak huruf 0.1em.
- Panel warna polos: y 1130-1920.
- Judul: di tengah dalam area x 50-1030, y 1210-1582. Playfair Display 900, 112/118 px, kapital, angka lining, maksimal 6 kata dan 3 baris.
- Garis 2 px di y 1604, lalu "KRONIKA NUSANTARA" 32 px.
- Kredit di y 1730: Lora 500, 28 px, "Foto: Koleksi Universitas Leiden".
- Grid profil memotong ke 3:4 (y 240-1680). Judul dan label harus selalu di dalam area ini.

## Warna panel, bergantian per posting
| Panel | Latar | Teks | Label (latar / teks) |
|---|---|---|---|
| Emas | #bfa05a | #1a1005 | #1a1005 / #f1e8ce |
| Krem | #f1e8ce | #1a1005 | #1a1005 / #f1e8ce |
| Gelap | #1a1005 | #f1e8ce | #bfa05a / #1a1005 |

Urutan: emas, krem, gelap, lalu ulang. Jangan memakai warna yang sama dua kali berturut-turut.

## Foto
- Naikkan kontras sampai putihnya benar-benar putih. Jangan digelapkan atau diberi overlay.
- Pakai foto, gravir, atau detail peta. Hindari halaman teks buku sebagai gambar utama.
- Cocokkan gambar dengan ceritanya. Kalau hanya ilustrasi, tulis "Ilustrasi suasana:" di kredit.

## Label seri
Tokoh, Detektif Arsip, Baca Nisan, Perang Laut, VOC, Jalur Rempah, Pelayaran, Banten Lama.

## Cara pakai (wajib untuk setiap reel baru)
1. Taruh `reel.mp4` di `posts/NNN/`, lalu jalankan `tools/cover/buat_cover.py` (contoh ada di awal skrip).
2. Skrip membuat `cover.jpg` dan `reel-cover.mp4` (cover disisipkan 0,3 detik di akhir video; `reel.mp4` tidak berubah).
3. Salin `video_url` dan `thumb_offset` yang dicetak ke entri post di `schedule.json`.

Make mengambil frame cover dari `thumb_offset` (milidetik). Kalau kolom itu kosong, Make memakai frame detik ke-1 seperti sebelumnya.
