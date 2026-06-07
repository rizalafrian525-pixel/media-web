from flask import Flask, render_template, request, send_file, jsonify
import yt_dlp
import os
import glob

app = Flask(__name__)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def get_info(url):
    opts = {
        "quiet": True,
        "skip_download": True
    }

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)

        return {
            "title": info.get("title", "No title"),
            "thumbnail": info.get("thumbnail"),
            "duration": info.get("duration"),
            "uploader": info.get("uploader")
        }


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/preview", methods=["POST"])
def preview():
    url = request.form.get("url")

    try:
        info = get_info(url)
        return jsonify({
            "status": "ok",
            "data": info
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })


@app.route("/download", methods=["POST"])
def download():
    url = request.form.get("url")

    try:
        before = set(glob.glob(f"{DOWNLOAD_DIR}/*"))

        ydl_opts = {
            "format": "bestvideo+bestaudio/best",
            "merge_output_format": "mp4",
            "outtmpl": f"{DOWNLOAD_DIR}/%(title)s.%(ext)s",
            "quiet": True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        after = set(glob.glob(f"{DOWNLOAD_DIR}/*"))
        new_files = list(after - before)

        if not new_files:
            return "File gagal dibuat"

        file_path = max(new_files, key=os.path.getctime)

        return send_file(
            file_path,
            as_attachment=True
        )

    except Exception as e:
        return str(e)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
