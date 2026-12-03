<div align="center">

# 🔐 CRR PassGen

**An NLP research prototype that turns your own documents, voice notes and videos into memorable password candidates, and shows how quickly those candidates could be brute-forced.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=flat-square&logo=flask&logoColor=white)
![Whisper](https://img.shields.io/badge/OpenAI-Whisper-412991?style=flat-square&logo=openai&logoColor=white)
![spaCy](https://img.shields.io/badge/spaCy-NER-09A3D5?style=flat-square&logo=spacy&logoColor=white)
![Hugging Face](https://img.shields.io/badge/🤗-GPT--2-FFD21E?style=flat-square)

### [🌐 Live demo](https://crr-passgen.onrender.com/) · [Run locally](#-run-locally) · [How it works](#-how-it-works)

<img width="900" alt="CRR PassGen interface" src="https://github.com/user-attachments/assets/9154611c-f240-4957-8851-d8e58aab8025" />

</div>

---

## 💡 The idea

Strong random passwords are hard to remember, and memorable ones are easy to guess. CRR PassGen tests a middle ground. It pulls **names, dates, places and organisations** out of content you provide, lets you choose which terms matter, and combines them into candidate strings. It then estimates how long a brute-force attack would take.

> [!WARNING]
> This is an **academic experiment**, not a password manager. Passwords built from personal facts can be guessed in targeted attacks. Use a password manager for real accounts, and don't upload sensitive files to the public demo.

## ✨ Features

- 📄 **Document input:** extract text from PDF and DOCX
- 🎙️ **Audio and video input** *(full version)*: transcription with OpenAI Whisper; video audio is extracted with pydub + FFmpeg
- 🧠 **Entity extraction:** spaCy NER combined with GPT-2-based processing *(full version)*, or lightweight heuristics *(hosted demo)*
- ✅ **Pick your terms:** review the extracted names, dates and keywords before generating
- 🔑 **Candidate generation:** `Word` + `symbol` + `Word` + `3 digits`, built with Python's `secrets` module
- ⏳ **Crack-time estimate:** keyspace size at an illustrative 1 billion guesses per second

## 🧭 Two versions in one repo

| | **Hosted demo** (`app.py`) | **Full ML version** (`app_full_local.py`) |
|---|---|---|
| Inputs | PDF, DOCX (8 MB limit) | PDF, DOCX, audio, video |
| Entity extraction | Regex heuristics | spaCy `en_core_web_sm` + GPT-2 |
| Transcription | – | Whisper `tiny` |
| Dependencies | `requirements.txt` (4 packages) | `requirements-local.txt` (PyTorch, Whisper, Transformers…) |
| Runs on | Render free tier | Your machine (needs a few GB of disk for models) |

## 🚀 Run locally

### Option A: lightweight demo (about 1 minute)

```bash
git clone https://github.com/vijayadi090405/crr-passgen.git
cd crr-passgen

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000**.

### Option B: full ML version (audio, video, NER)

**Prerequisites:** Python 3.10–3.11 and **[FFmpeg](https://ffmpeg.org/download.html)** on your `PATH` (check with `ffmpeg -version`).

```bash
# inside the activated virtual environment
pip install -r requirements-local.txt
python -m spacy download en_core_web_sm
python app_full_local.py
```

Open **http://127.0.0.1:5000**. The first launch downloads the Whisper and GPT-2 weights, so give it a few minutes. Uploaded files are saved to `uploads/`, which is cleared automatically every minute.

<details>
<summary><b>Troubleshooting</b></summary>

- **`torch` fails to install:** use Python 3.10 or 3.11 and follow the selector at [pytorch.org](https://pytorch.org/get-started/locally/) to install a CPU build first.
- **`FileNotFoundError: ffmpeg`:** FFmpeg isn't on your `PATH`. Install it and restart the terminal.
- **`Can't find model 'en_core_web_sm'`:** run `python -m spacy download en_core_web_sm` again inside the venv.

</details>

## ⚙️ How it works

```mermaid
flowchart LR
    U[Upload] --> T{File type}
    T -- PDF / DOCX --> X[Text extraction]
    T -- Audio --> W[Whisper transcription]
    T -- Video --> F[FFmpeg → WAV] --> W
    W --> X
    X --> N[spaCy NER + GPT-2]
    N --> S[User selects terms]
    S --> G[Candidate generator]
    G --> A[Crack-time estimate]
```

## 📁 Project structure

```text
crr-passgen/
├── app.py                  # hosted demo (Flask, heuristics)
├── app_full_local.py       # full ML pipeline (Whisper, spaCy, GPT-2)
├── requirements.txt        # hosted demo dependencies
├── requirements-local.txt  # full version dependencies
├── Procfile · runtime.txt  # Render deployment
├── templates/index.html    # UI
└── static/style.css
```

## ☁️ Deploy your own (Render, free)

| Setting | Value |
|---|---|
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn app:app --workers 1 --threads 4 --timeout 120` |

Free instances sleep after inactivity, so the first request can take about a minute.

## 🔭 What I learned / next steps

- The crack-time number only measures keyspace. Real attackers use dictionaries of personal facts, which is exactly why this approach is weak. The next step is to score candidates with [zxcvbn](https://github.com/dropbox/zxcvbn) for an honest strength estimate.
- Pin exact versions in `requirements-local.txt` for reproducible installs.
