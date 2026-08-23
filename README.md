# Misinfo Guard 🛡️

Misinfo Guard is an intelligent, Django-based fact-checking web application designed to combat misinformation and verify claims seamlessly. It uses state-of-the-art AI, OCR, local semantic search, and web scraping to provide an accurate verdict (Supported, Refuted, or Unverified) with detailed explanations and confidence scores.

## ✨ Features

- **Multi-Modal Input:** Verify text claims, image claims (using Tesseract OCR), and URLs.
- **Asynchronous Processing:** Powered by Celery to process complex fact-checking pipelines in the background.
- **Local Knowledge Base:** Employs FAISS and `sentence-transformers` to search against a curated, local knowledge base for semantic similarities.
- **Web Evidence Retrieval:** Integrates with the **Serper API** (Google Search) to fetch the latest relevant evidence from the web.
- **AI-Powered Analysis:** Leverages **Groq API** with the `llama-3.3-70b-versatile` model for:
  - Cleaning messy OCR text.
  - Detecting satire and malinformation.
  - Paraphrasing claims for expanded search queries.
  - Judging claims based on local and web evidence (AI Judge).
  - Adversarial robustness (checking semantic consistency across rewording).
- **Temporal Fact-Checking:** Analyzes claims differently based on their timeframe (Today, Ongoing, Historical).

## 🛠️ Technology Stack

- **Backend:** Python, Django, Celery
- **Database:** SQLite (default), extensible to PostgreSQL
- **AI/ML:**
  - `sentence-transformers` (`paraphrase-multilingual-MiniLM-L12-v2`)
  - FAISS (Facebook AI Similarity Search)
  - Groq API (Llama 3.3 70B)
- **APIs & Tools:** Serper API (Web Search), Tesseract OCR (Image text extraction)

## ⚙️ Setup & Installation

### 1. Prerequisites
- Python 3.9+
- Redis (for Celery broker)
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) (Must be installed and added to your system path. By default, the app looks for it at `C:\Program Files\Tesseract-OCR\tesseract.exe`)

### 2. Clone the Repository
```bash
git clone https://github.com/Thejasvikrishna/Misinfo_guard.git
cd Misinfo_guard
```

### 3. Create a Virtual Environment and Install Dependencies
```bash
python -m venv misinfo_venv
# On Windows
misinfo_venv\Scripts\activate
# On macOS/Linux
source misinfo_venv/bin/activate

pip install -r requirements.txt
```
*(Note: If `requirements.txt` is missing, ensure you install `django`, `celery`, `redis`, `pytesseract`, `Pillow`, `groq`, `faiss-cpu`, `sentence-transformers`, `requests`)*

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your API keys:
```env
GROQ_API_KEY=your_groq_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

### 5. Initialize the Database and Local Vector Index
Run migrations to set up the database:
```bash
python manage.py makemigrations
python manage.py migrate
```
Ensure you have the FAISS index (`misinfo_index.bin`) generated in your root directory. If a script like `init_faiss.py` exists, run it:
```bash
python init_faiss.py
```

### 6. Start the Servers

You will need two terminal windows running in your virtual environment:

**Terminal 1: Start the Django Development Server**
```bash
python manage.py runserver
```

**Terminal 2: Start the Celery Worker**
```bash
celery -A core worker --loglevel=info -P gevent
```
*(Note: On Windows, using the `-P gevent` or `-P solo` pool is recommended for Celery).*

## 🚀 How it Works

1. **Submission:** A user submits a claim (text or image) via the Django frontend.
2. **Task Queue:** The claim is saved to the database and a Celery background task is triggered.
3. **Extraction & Cleaning:** If an image is uploaded, Tesseract OCR extracts the text, which is then cleaned by the LLM.
4. **Retrieval (RAG):** The AI Engine fetches evidence from the local FAISS index and the web via Serper API.
5. **Verdict Generation:** The `llama-3.3-70b-versatile` model analyzes the evidence against the claim under strict temporal rules.
6. **Result:** The system outputs a verdict: **SUPPORTED**, **REFUTED**, or **UNVERIFIED**, alongside a confidence score and a detailed explanation.

## 🤝 Contributing
Contributions, issues, and feature requests are welcome!

## 📜 License
This project is licensed under the MIT License.
