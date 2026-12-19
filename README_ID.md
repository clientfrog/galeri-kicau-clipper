# Galeri Kicau Clipper Universal — YouTube Edition (MVP)

## Fungsi versi awal
- Dibuka melalui browser HP.
- Memvalidasi link YouTube dan menampilkan pemutar embed.
- Menerima unggahan video milik sendiri/berizin.
- Memotong berdasarkan waktu mulai dan akhir.
- Menghasilkan MP4 vertikal 9:16 menggunakan FFmpeg.

## Batasan penting
Versi ini BELUM memiliki AI otomatis untuk memilih 5–10 momen, subtitle otomatis, atau unduh video YouTube. Link YouTube hanya untuk pemutar dan referensi timestamp. Jangan gunakan aplikasi untuk mengunduh atau mengolah konten yang tidak kamu miliki atau tidak punya izin untuk digunakan.
Server gratis seperti Render dapat tidur, memiliki batas sumber daya, dan filesystem sementara. File yang diunggah/hasil ekspor dapat hilang saat server restart/deploy. Jangan unggah video pribadi/sensitif.

## Jalankan lokal
Membutuhkan Python 3.10+ dan FFmpeg:
1. `pip install -r requirements.txt`
2. Jalankan `python app.py`
3. Buka `http://127.0.0.1:5000`

## Deploy Render
1. Ekstrak ZIP dan unggah folder proyek ke repositori GitHub.
2. Di Render, buat New > Blueprint dan pilih repositori tersebut.
3. Render membaca `render.yaml`.
4. Setelah deploy, buka URL layanan dari Chrome HP.

Catatan: instalasi paket sistem FFmpeg pada Render bisa berubah sesuai image/runtime. Jika build gagal, gunakan Dockerfile berbasis Debian/Python dan instal ffmpeg melalui apt.
