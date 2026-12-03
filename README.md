# CRR PassGen — Hosted Demo

A lightweight hosted demonstration of the original CRR PassGen project. It keeps the Flask + HTML/CSS interface and supports PDF/DOCX text extraction, heuristic entity suggestions, candidate generation, and an illustrative password analysis.

## Hosted demo limitations

- The hosted version does **not** run Whisper, GPT-2, or spaCy. It uses lightweight rule-based suggestions instead.
- Hosted uploads are temporary and deleted after processing. Do not upload sensitive documents.
- The password candidates are derived from personal context and are **not recommended for real accounts**. Personal facts can make passwords easier to guess. Use a reputable password manager to generate unique random passwords for real accounts.
- The crack-time display is a simplified illustration, not a security audit or guarantee.

## Run locally (hosted-demo mode)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## Run the original ML/audio-video version locally

The original source is preserved as `app_full_local.py`, with its original dependencies in `requirements-local.txt`. The original entry point expects Whisper, spaCy's `en_core_web_sm` model, GPT-2, PyTorch and FFmpeg. To use it, install those dependencies and run `python app_full_local.py` after reviewing/configuring the original code. This legacy version is preserved separately and is not used by the hosted deployment.

## Deploy on Render (free)

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app --workers 1 --threads 4 --timeout 120`
- Select the **Free** web service plan.

Free services sleep after inactivity and have an ephemeral filesystem. This demo stores no persistent user data.
