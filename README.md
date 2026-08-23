<p align="center">
  <img src="static/images/logo.png" alt="Misinfo Guard Logo" width="180"/>
</p>

<h1 align="center">Misinfo Guard 🛡️</h1>

<p align="center">
  <strong>An AI-powered, real-time misinformation detection and fact-checking platform</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Django-6.0-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django">
  <img src="https://img.shields.io/badge/Celery-Async%20Queue-37814A?style=for-the-badge&logo=celery&logoColor=white" alt="Celery">
  <img src="https://img.shields.io/badge/Redis-Broker-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis">
  <img src="https://img.shields.io/badge/Groq-LLaMA%203.3%2070B-F55036?style=for-the-badge" alt="Groq">
  <img src="https://img.shields.io/badge/FAISS-Vector%20Search-0066CC?style=for-the-badge" alt="FAISS">
  <img src="https://img.shields.io/badge/Tesseract-OCR-5C2D91?style=for-the-badge" alt="Tesseract">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License">
</p>

---

## 📖 Overview

**Misinfo Guard** is a sophisticated, production-ready fact-checking web application built for the modern age of viral misinformation. It combines a local semantic knowledge base, live web search, and a large language model to provide an objective, transparent verdict on any claim — whether it's a text snippet, a viral screenshot, or a news URL.

In an era where false information spreads faster than the truth, Misinfo Guard acts as an intelligent shield, helping users verify what they read before they share it. The entire analysis pipeline runs **asynchronously in the background**, so the user never has to wait for a long blocking operation.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 📝 **Text Claims** | Paste any claim, social media post, or rumour for instant analysis |
| 🖼️ **Image / Screenshot OCR** | Upload a screenshot of a viral post — Tesseract extracts the text and the AI cleans it up |
| 🔗 **News URL** | Paste any news article link and verify the claim it contains |
| ⏱️ **Temporal Filtering** | Tag a claim as *Today*, *Ongoing/Recent*, or *Past/Historical* for time-aware verdicts |
| 🧠 **AI-Powered Judging** | Meta's LLaMA 3.3 70B (via Groq) delivers strict, evidence-grounded verdicts |
| 🔎 **Hybrid Evidence Retrieval** | Combines local FAISS vector search + live Google Search (Serper API) |
| 🔄 **Query Expansion** | Generates paraphrases of the claim to broaden search and handle typos |
| 🎭 **Satire Detection** | Pre-classifies claims to detect satire, parody, or malinformation |
| ⚡ **Async Processing** | Celery + Redis task queue — the UI polls in real-time without blocking |
| 👍 **User Feedback** | Users can mark verdicts as correct/incorrect to improve model trust |
| 🌐 **REST API** | Full DRF-powered API at `/api/v1/` for programmatic access |

---

## 🏗️ Architecture & How It Works

```
User Submits Claim (Text / Image / URL)
         │
         ▼
[Django REST API] → Saves Claim to DB → Fires Celery Task
         │
         ▼
[Celery Worker picks up the task]
         │
         ├─── (Image?) ──► [Tesseract OCR] ──► [LLM Text Cleaner]
         │
         ├─── STEP 1: EVIDENCE RETRIEVAL ─────────────────────────────────┐
         │       ├── [FAISS Local DB] (semantic vector search)            │
         │       └── [Serper API] (Google Search, up to 8 web results)   │
         │                 └── Query Expansion (LLM Paraphrases) ────────►┘
         │
         ├─── STEP 2: AI JUDGE (Groq / LLaMA 3.3 70B)
         │       └── Strict temporal rules applied (Today / Ongoing / Historical)
         │       └── Verdict: SUPPORTED | REFUTED | UNVERIFIED
         │
         └─── STEP 3: SAVE VERDICT to DB
                       └── Status → COMPLETED

[Frontend polls /api/v1/claims/<id>/ every 1.5s]
         └── When COMPLETED → Renders verdict, confidence score & evidence citations
```

---

## 🛠️ Technology Stack

### Backend
- **Python 3.9+** — Core language
- **Django 6.0** — Web framework and ORM
- **Django REST Framework** — RESTful API layer
- **Celery** — Distributed async task queue (background processing)
- **Redis** — Message broker for Celery (runs via WSL on Windows)
- **SQLite** — Default database (easily swappable with PostgreSQL)

### AI & Machine Learning
- **Groq API** — Cloud inference for `llama-3.3-70b-versatile` (zero-latency LLM)
- **sentence-transformers** — `paraphrase-multilingual-MiniLM-L12-v2` for multilingual embeddings
- **FAISS** — Facebook AI Similarity Search for fast local vector retrieval
- **Tesseract OCR** — Text extraction from images and screenshots

### APIs & Integrations
- **Serper API** — Real-time Google Search results for live web evidence
- **CORS Headers** — `django-cors-headers` for cross-origin support

### Frontend
- **Vanilla HTML/JS/CSS** — Lightweight, dependency-free UI
- **Tailwind CSS** (CDN) — Utility-first styling
- **Plus Jakarta Sans** (Google Fonts) — Modern typography

---

## 📁 Project Structure

```
misinfo_guard/
├── core/                     # Django project settings and config
│   ├── settings.py           # Main configuration (Celery, DB, static files)
│   ├── urls.py               # Root URL configuration
│   ├── celery.py             # Celery application instance
│   ├── asgi.py
│   └── wsgi.py
│
├── verifier/                 # Core fact-checking Django app
│   ├── models.py             # Claim, Evidence, Verdict models
│   ├── views.py              # API ViewSet + home view
│   ├── serializers.py        # DRF serializers
│   ├── tasks.py              # Celery task: full 5-step pipeline
│   ├── ai_engine.py          # MisinfoEngine class (FAISS, Groq, Serper)
│   ├── utils.py              # Utility helpers
│   ├── admin.py              # Django admin registration
│   ├── apps.py
│   ├── initialize_rag.py     # Script to seed RAG knowledge base
│   ├── migrations/           # Database migration history
│   └── templates/
│       └── verifier/
│           └── index.html    # Single-page frontend UI
│
├── static/
│   └── images/
│       └── logo.png          # Application logo
│
├── init_faiss.py             # Script to build the FAISS vector index
├── misinfo_index.bin         # Pre-built FAISS index (binary)
├── manage.py                 # Django management CLI
├── .env                      # 🔒 API keys (NOT committed to Git)
└── .gitignore
```

---

## ⚙️ Setup & Installation

### Prerequisites

Before you begin, make sure you have the following installed:

1.  **Python 3.9+**
2.  **WSL (Windows Subsystem for Linux)** — Required to run Redis on Windows
3.  **Redis** — Inside WSL, install with `sudo apt install redis-server`
4.  **Tesseract OCR** — Download the Windows installer from the [UB-Mannheim Tesseract Wiki](https://github.com/UB-Mannheim/tesseract/wiki). The app expects it at:
    ```
    C:\Program Files\Tesseract-OCR\tesseract.exe
    ```

---

### Step 1: Clone the Repository

```bash
git clone https://github.com/Thejasvikrishna/Misinfo_guard.git
cd Misinfo_guard
```

### Step 2: Create & Activate a Virtual Environment

```bash
python -m venv misinfo_venv

# On Windows (PowerShell)
misinfo_venv\Scripts\Activate.ps1

# On macOS / Linux
source misinfo_venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install django djangorestframework celery redis django-cors-headers \
            python-decouple requests pillow pytesseract groq \
            faiss-cpu sentence-transformers
```

### Step 4: Configure Environment Variables

Create a `.env` file in the **project root** (`misinfo_guard/`) with the following:

```env
# Django
SECRET_KEY=your-very-secret-django-key-here
DEBUG=True

# Celery / Redis
REDIS_URL=redis://127.0.0.1:6379/0

# AI & Search APIs
GROQ_API_KEY=your_groq_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

> **Get your API keys here:**
> - Groq: [https://console.groq.com/keys](https://console.groq.com/keys) *(free tier available)*
> - Serper: [https://serper.dev/](https://serper.dev/) *(free tier available)*

### Step 5: Run Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Build the FAISS Vector Index

This script encodes the knowledge base and saves the `misinfo_index.bin` file:

```bash
python init_faiss.py
```

---

## 🚀 Running the Application

You need **3 separate terminal windows** running simultaneously.

### Terminal 1 — Start Redis (in WSL)

Open WSL (Ubuntu or any distro) and run:

```bash
# If Redis is not installed yet:
sudo apt update && sudo apt install redis-server -y

# Start the Redis server
sudo service redis-server start

# Verify it's running (should return PONG)
redis-cli ping
```

> ⚠️ **Windows Users:** Redis does not have a native Windows build. You **must** run it inside WSL. The app connects to it at `redis://127.0.0.1:6379/0` which works from Windows because WSL bridges the network.

### Terminal 2 — Start the Celery Worker (in your venv)

```bash
# Activate your virtual environment first
misinfo_venv\Scripts\Activate.ps1

celery -A core worker --loglevel=info -P gevent
```

> 💡 On Windows, use `-P gevent` or `-P solo` instead of the default pool to avoid compatibility issues.

### Terminal 3 — Start the Django Development Server (in your venv)

```bash
# Activate your virtual environment first
misinfo_venv\Scripts\Activate.ps1

python manage.py runserver
```

Now open your browser and visit: **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

---

## 🔌 REST API Reference

The API is available at `/api/v1/`. You can also use the built-in DRF browsable API.

### Submit a Claim — `POST /api/v1/claims/`

Accepts `multipart/form-data`.

| Field | Type | Required | Description |
|---|---|---|---|
| `claim_type` | string | ✅ | `text`, `image`, or `url` |
| `claim_text` | string | Conditional | The claim text (for `text`/`url` types) |
| `image` | file | Conditional | Image file (for `image` type) |
| `timeframe` | string | ❌ | `today`, `ongoing`, or `historical` (default: `ongoing`) |

**Response:**
```json
{
  "id": 42,
  "status": "PENDING",
  "claim_type": "text",
  "claim_text": "India declared war on Iran in 2026.",
  ...
}
```

### Poll for Results — `GET /api/v1/claims/<id>/`

Poll this endpoint every ~1.5 seconds. When `status` is `COMPLETED`, the `verdict` field will be populated.

**Response (COMPLETED):**
```json
{
  "id": 42,
  "status": "COMPLETED",
  "verdict": {
    "stance": "REFUTED",
    "explanation": "Government sources confirm no military conflict between India and Iran...",
    "confidence": 0.91
  },
  "evidences": [
    { "source_url": "https://...", "text": "...", "score": 0.75 }
  ]
}
```

### Submit Feedback — `POST /api/v1/claims/<id>/feedback/`

```json
{ "is_correct": true }
```

---

## 🤖 AI Engine Deep Dive

The `MisinfoEngine` class in [`verifier/ai_engine.py`](verifier/ai_engine.py) is the brain of the system. Here's what each method does:

| Method | Purpose |
|---|---|
| `search_local()` | Searches the FAISS index using cosine similarity to find relevant local knowledge |
| `search_web()` | Calls the Serper API to fetch up to 5 live Google search results, with optional time filters |
| `get_top_evidence()` | Orchestrates hybrid retrieval — combines local + web, deduplicates, and limits to 8 results |
| `expand_claim()` | Calls LLaMA to generate 2 neutral paraphrases for better search coverage |
| `call_ai_judge()` | The main verdict engine — sends the claim + all evidence to LLaMA with strict temporal rules |
| `clean_claim_text()` | Strips OCR noise from image text to extract the core factual claim |
| `pre_classify_claim()` | Detects satire, parody, or malinformation before fact-checking |
| `call_adversarial_judge()` | Checks if the verdict stays consistent when the claim is reworded (adversarial robustness) |
| `normalize_confidence()` | Normalises LLM confidence output (handles both `0.85` and `"85"` and `"high"`) |

---

## 🗃️ Database Models

### `Claim`
Stores the user's submission and its processing status.
- `claim_type` — `text`, `image`, or `url`
- `claim_text` — The extracted/submitted text
- `image` — Uploaded image file path
- `status` — `PENDING` → `PROCESSING` → `COMPLETED` / `ERROR`
- `timeframe` — `today`, `ongoing`, `historical`
- `is_correct` — User feedback (nullable boolean)

### `Evidence`
Stores individual pieces of evidence gathered during analysis.
- `claim` — FK to `Claim`
- `source_url` — URL of the evidence source (web or local DB)
- `text` — The evidence snippet text
- `score` — Relevance score

### `Verdict`
Stores the final AI-generated verdict (1-to-1 with `Claim`).
- `stance` — `SUPPORTED`, `REFUTED`, or `UNVERIFIED`
- `explanation` — Detailed reasoning from the LLM
- `confidence` — Float between 0.0 and 1.0

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to open an issue or submit a pull request.

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📜 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ as a 4th Semester PBL Project
</p>
