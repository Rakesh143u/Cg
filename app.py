from flask import Flask, render_template, request, send_file, redirect, url_for, flash
from werkzeug.utils import secure_filename
from steg.core import encode_image, decode_image
import os
import uuid
import logging
from PIL import Image, UnidentifiedImageError

logging.basicConfig(level=logging.DEBUG)

app = Flask(
    __name__,
    template_folder=os.path.join("web", "templates"),
    static_folder=os.path.join("web", "static")
)
# In production, load from environment or .env
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-me-to-a-secure-random-value")

BASE_DIR = os.path.dirname(__file__)
UPLOAD_DIR = os.path.join(BASE_DIR, "web", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXT = {"png"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/stego", methods=["POST"])
def stego():
    if "image" not in request.files:
        flash("No file part")
        return redirect(url_for("index"))
    file = request.files["image"]
    message = request.form.get("message", "")
    password = request.form.get("password", None) or None
    if file.filename == "" or not allowed_file(file.filename):
        flash("Please upload a PNG image.")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    uid = str(uuid.uuid4())[:8]
    in_path = os.path.join(UPLOAD_DIR, f"in_{uid}_{filename}")
    out_name = f"stego_{uid}_{filename}"
    out_path = os.path.join(UPLOAD_DIR, out_name)

    try:
        file.save(in_path)
        # quick verify
        with Image.open(in_path) as im:
            im.verify()
            logging.debug("Uploaded image format: %s", im.format)
        encode_image(in_path, out_path, message.encode("utf-8"), password=password)
        return render_template("result.html", stego_name=out_name)
    except UnidentifiedImageError:
        logging.exception("Uploaded file is not a valid image")
        return render_template("result.html", error="Uploaded file is not a valid image.")
    except Exception as e:
        logging.exception("Encoding failed")
        return render_template("result.html", error=f"Encoding failed: {e}")

@app.route("/extract", methods=["POST"])
def extract():
    if "image" not in request.files:
        flash("No file part")
        return redirect(url_for("index"))
    file = request.files["image"]
    password = request.form.get("password", None) or None
    if file.filename == "" or not allowed_file(file.filename):
        flash("Please upload a PNG image.")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    uid = str(uuid.uuid4())[:8]
    in_path = os.path.join(UPLOAD_DIR, f"in_{uid}_{filename}")

    try:
        file.save(in_path)
        with Image.open(in_path) as im:
            im.verify()
        message_bytes = decode_image(in_path, password=password)
        message = message_bytes.decode("utf-8", errors="replace")
        return render_template("result.html", extracted=message)
    except UnidentifiedImageError:
        logging.exception("Uploaded file is not a valid image")
        return render_template("result.html", error="Uploaded file is not a valid image.")
    except Exception as e:
        logging.exception("Decoding failed")
        return render_template("result.html", error=f"Decoding failed: {e}")

@app.route("/download/<name>")
def download(name):
    path = os.path.join(UPLOAD_DIR, name)
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    flash("File not found")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)