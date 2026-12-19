import os, re, uuid, subprocess
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

ROOT = Path(__file__).resolve().parent
UPLOAD = ROOT / "uploads"
OUTPUT = ROOT / "outputs"
UPLOAD.mkdir(exist_ok=True); OUTPUT.mkdir(exist_ok=True)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024
ALLOWED = {".mp4", ".mov", ".mkv", ".webm"}

def valid_youtube(url):
    pattern = r"^https?://(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[\w-]{6,}"
    return bool(re.match(pattern, url.strip()))
@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/validate")
def validate():
    url = request.form.get("url", "").strip()
    if not valid_youtube(url):
        return jsonify(ok=False, error="Link YouTube tidak valid. Gunakan URL video biasa atau youtu.be."), 400
    # Embed/playback link only; no downloading or bypassing YouTube restrictions.
    return jsonify(ok=True, embed=url.replace("watch?v=", "embed/").replace("youtu.be/", "www.youtube.com/embed/").split("&")[0])

@app.post("/api/upload")
def upload():
    f = request.files.get("video")
    if not f or not f.filename:
        return jsonify(ok=False, error="Pilih file video terlebih dahulu."), 400
    ext = Path(secure_filename(f.filename)).suffix.lower()
    if ext not in ALLOWED:
        return jsonify(ok=False, error="Format yang didukung: MP4, MOV, MKV, WEBM."), 400
    name = uuid.uuid4().hex + ext
    f.save(UPLOAD / name)
    return jsonify(ok=True, file=name, message="Video berhasil diunggah.")

@app.post("/api/clip")
def clip():
    data = request.get_json(force=True)
    name = data.get("file", "")
    source = (UPLOAD / name).resolve()
    if source.parent != UPLOAD.resolve() or not source.exists():
        return jsonify(ok=False, error="File video tidak ditemukan. Unggah ulang."), 400
    try:
        start = float(data.get("start", 0)); end = float(data.get("end", 0))
    except (TypeError, ValueError):
        return jsonify(ok=False, error="Waktu klip tidak valid."), 400
    duration = end - start
    if start < 0 or duration <= 0 or duration > 1800:
        return jsonify(ok=False, error="Pastikan waktu akhir lebih besar dari waktu awal. Maksimal 30 menit per klip."), 400
    out = uuid.uuid4().hex + ".mp4"
    dest = OUTPUT / out
    cmd = ["ffmpeg", "-y", "-ss", str(start), "-i", str(source), "-t", str(duration),
           "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", str(dest)]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=900)
    except FileNotFoundError:
        return jsonify(ok=False, error="FFmpeg belum tersedia di server."), 500
    except subprocess.CalledProcessError as e:
        return jsonify(ok=False, error="Gagal memproses video. Coba file MP4 lain atau klip lebih pendek."), 500
    except subprocess.TimeoutExpired:
        return jsonify(ok=False, error="Proses terlalu lama dan dihentikan server. Coba klip lebih pendek."), 504
    return jsonify(ok=True, download=f"/download/{out}")

@app.get("/download/<name>")
def download(name):
    return send_from_directory(OUTPUT, name, as_attachment=True)

@app.get("/health")
def health():
    return {"ok": True, "app": "Galeri Kicau Clipper Universal"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
