<div align="center">

# CRR PassGen

**A research prototype for generating memorable password candidates from a user's own contextual information.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![NLP](https://img.shields.io/badge/NLP-SpaCy%20%7C%20GPT--2-blueviolet)

[Setup](#getting-started) · [How it works](#how-it-works) · [Live Demo](#demo)

</div>

## Overview

CRR PassGen explores whether personal context can help people create password candidates that are easier for them to remember. A user supplies an audio, video, or supported document file; the application extracts text, identifies contextual entities, and generates candidate strings based on selected words and combinations.

The project combines speech transcription, document parsing, named-entity extraction, a language-model component, and a Flask web interface.

## Features

- Upload workflow for audio, video, PDF, and DOCX inputs as supported by the application.
- Audio transcription using OpenAI Whisper (Tiny model).
- PDF and DOCX text extraction.
- Entity extraction using spaCy (`en_core_web_sm`) and GPT-2-based processing.
- Candidate password generation from extracted personal-context terms.
- A basic brute-force-position/time estimate in the prototype.
- Periodic cleanup of files in the upload directory.

## Technology stack

- Python and Flask
- OpenAI Whisper (`tiny`)
- spaCy (`en_core_web_sm`)
- Hugging Face Transformers / GPT-2
- PyTorch
- pdfplumber and python-docx
- pydub and FFmpeg

## Repository structure

```text
crr-passgen/
├── app.py
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   └── style.css
├── uploads/              # Runtime-only; never commit uploaded files
├── docs/
│   └── screenshots/
├── README.md
└── .gitignore
```

## Getting started

### Prerequisites

- Python 3.10 or a compatible version supported by the installed PyTorch/Whisper packages.
- FFmpeg installed and available on your system PATH for audio/video decoding.
- Internet access on first run to download the Whisper and GPT-2 model files and the spaCy language model.
- Sufficient memory and disk space for the ML dependencies and model weights.

### 1. Clone the repository

```bash
git clone https://github.com/vijayadi090405/crr-passgen.git
cd crr-passgen
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

If installation fails, check the PyTorch and Whisper compatibility for your Python version and operating system. FFmpeg is a separate system dependency and is not installed by `pip install`.

### 4. Run the application

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## How it works

1. The user uploads a supported file through the Flask interface.
2. Audio is transcribed with Whisper; PDF/DOCX content is extracted with the corresponding parser. Video processing extracts its audio track before transcription.
3. spaCy identifies entities such as people, dates, locations, and organisations. The GPT-2 component is also used in the entity-processing pipeline.
4. The extracted terms are combined into candidate strings.
5. The application displays the candidates and a prototype brute-force estimate.

## Security and limitations

**This is an experimental academic prototype, not a password manager or a production-grade password generator.** The current candidate-generation logic uses words from personal information. Personal facts can often be discovered or guessed by people who know the user, and predictable transformations of those facts can be vulnerable to targeted guessing. The displayed brute-force estimate is a simplified model and must not be interpreted as a real-world security guarantee.

Do not use generated candidates to protect important accounts. Do not upload real resumes, private recordings, identity documents, or other sensitive information to a public demo. For a future security-focused version, use a cryptographically secure random generator, avoid deriving secrets from public personal facts, evaluate candidates with established password-strength methods, and make file retention/deletion behaviour explicit and testable.

Other implementation notes:

- Model loading at application startup can make the first launch slow and memory-intensive.
- The current dependency list is unpinned and should be converted to a tested, reproducible lock/pinned requirements file before deployment.
- Test upload validation, file-size limits, cleanup behaviour, and error handling before exposing the service publicly.

## Demo

- **Screenshots:**
<img width="1147" height="828" alt="image" src="https://github.com/user-attachments/assets/9154611c-f240-4957-8851-d8e58aab8025" />
- **Live demo:** 
https://crr-passgen.onrender.com/

## Disclaimer

This project is intended for learning and research. It does not guarantee password strength or account security. Users should use a reputable password manager and randomly generated unique passwords for real accounts.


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
