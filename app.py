import os
import re
import secrets
import tempfile
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB upload limit

ALLOWED_DOCUMENTS = {".pdf", ".docx"}


def extract_text_from_pdf(path):
    from pypdf import PdfReader
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()


def extract_text_from_docx(path):
    from docx import Document
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs).strip()


def extract_entities(text):
    """Lightweight heuristic extraction for the free hosted demo (not ML NER)."""
    dates = re.findall(
        r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2}(?:,\s*\d{4})?)\b",
        text, re.IGNORECASE
    )
    # Detect capitalized word groups as candidate names/organizations. Users choose
    # the relevant items themselves; this is intentionally presented as heuristic.
    phrases = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}\b", text)
    stop = {"The", "This", "That", "There", "When", "Where", "What", "With", "From", "Your", "Hello", "Dear"}
    candidates = list(dict.fromkeys(p for p in phrases if p.split()[0] not in stop))[:60]
    nouns = list(dict.fromkeys(re.findall(r"\b[a-zA-Z]{4,}\b", text)))[:60]
    return {
        "names": candidates,
        "dates": list(dict.fromkeys(dates)),
        "locations": [],
        "organizations": [],
        "nouns": nouns
    }


def generate_passwords_from_details(details, count=10):
    words = re.findall(r"[A-Za-z0-9]{2,}", details)
    words = list(dict.fromkeys(w for w in words if len(w) >= 2))
    if not words:
        return []
    symbols = "@#$%&*!"
    results = []
    seen = set()
    # Candidate strings are intentionally memorable, not cryptographically strong.
    for _ in range(300):
        a = secrets.choice(words)
        b = secrets.choice(words)
        if a.lower() == b.lower():
            continue
        candidate = f"{a}{secrets.choice(symbols)}{b}{secrets.randbelow(1000):03d}"
        if 10 <= len(candidate) <= 32 and candidate not in seen:
            seen.add(candidate)
            results.append(candidate)
        if len(results) >= count:
            break
    return results


def analyze_password(password):
    if not password:
        return {"position": 0, "time_required": 0, "human_time": "0s"}
    pool = 0
    if re.search(r"[a-z]", password): pool += 26
    if re.search(r"[A-Z]", password): pool += 26
    if re.search(r"\d", password): pool += 10
    if re.search(r"[^A-Za-z0-9]", password): pool += 32
    guesses = max(1, pool) ** len(password)
    seconds = guesses / 1_000_000_000  # illustrative fixed guess rate only
    if seconds < 60: human = f"{seconds:.2f} seconds"
    elif seconds < 3600: human = f"{seconds/60:.2f} minutes"
    elif seconds < 86400: human = f"{seconds/3600:.2f} hours"
    elif seconds < 31536000: human = f"{seconds/86400:.2f} days"
    else: human = f"{seconds/31536000:.2e} years"
    return {"position": guesses, "time_required": seconds, "human_time": human}


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "File is too large. Maximum upload size is 8 MB."}), 413


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok", "mode": "hosted-lightweight-demo"})


@app.route("/upload", methods=["POST"])
def upload():
    uploaded = request.files.get("file")
    filetype = request.form.get("type", "")
    if not uploaded or not uploaded.filename:
        return jsonify({"error": "Choose a file first."}), 400
    suffix = Path(secure_filename(uploaded.filename)).suffix.lower()
    if filetype != "document" or suffix not in ALLOWED_DOCUMENTS:
        return jsonify({"error": "Hosted demo supports PDF and DOCX documents. Audio/video processing remains local."}), 400
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            uploaded.save(tmp_path)
        text = extract_text_from_pdf(tmp_path) if suffix == ".pdf" else extract_text_from_docx(tmp_path)
        if not text:
            return jsonify({"error": "No readable text was found in this document."}), 400
        return jsonify({"text": text})
    except Exception as exc:
        app.logger.exception("Document extraction failed")
        return jsonify({"error": "Could not read this document. Check that it is a valid PDF or DOCX."}), 400
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


@app.route("/extract", methods=["POST"])
def extract():
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", ""))[:50000]
    if not text.strip():
        return jsonify({"error": "Enter or upload some text first."}), 400
    return jsonify(extract_entities(text))


@app.route("/generate-passwords", methods=["POST"])
def generate():
    payload = request.get_json(silent=True) or {}
    details = str(payload.get("text", ""))[:5000]
    if not details.strip():
        return jsonify({"error": "Select at least one piece of information."}), 400
    return jsonify(generate_passwords_from_details(details, 10))


@app.route("/analyze-password", methods=["POST"])
def analyze():
    payload = request.get_json(silent=True) or {}
    password = str(payload.get("password", ""))[:128]
    if not password:
        return jsonify({"error": "Password is required."}), 400
    return jsonify(analyze_password(password))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
