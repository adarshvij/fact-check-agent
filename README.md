<div align="center">

# 🔍 Fact-Check Agent

**AI-powered document fact-checking pipeline built with Streamlit, Gemini & Tavily**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.45+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![Tavily](https://img.shields.io/badge/Tavily-Search_API-00C896?style=for-the-badge)](https://tavily.com)

<br/>

Upload any PDF → Extract verifiable claims → Search the web for evidence → Get AI-verified verdicts

**All in a single click.**

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Demo](#-demo)
- [Architecture](#-architecture)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Configuration](#%EF%B8%8F-configuration)
- [Assessment Submission](#-assessment-submission)
- [Author](#-author)
- [Contributing](#-contributing)

---

## 🧭 Overview

**Fact-Check Agent** is an end-to-end AI pipeline that automates the fact-checking process for any PDF document. It leverages Google's **Gemini 2.5 Flash** for intelligent claim extraction and verification, and the **Tavily Search API** for real-time web evidence retrieval.

The result is a clean, interactive dashboard that tells you exactly which claims in your document are **Verified**, **Inaccurate**, or **False** — complete with confidence scores, reasoning, and corrected facts.

---

## 🎬 Demo

> Upload a PDF → Click **Run Fact Check** → Get results in seconds

| Step | What Happens |
|------|-------------|
| 📄 **Upload** | Drop a PDF into the upload zone |
| 🧠 **Extract** | AI identifies all verifiable factual claims |
| 🌐 **Search** | Each claim is searched against live web sources |
| ⚖️ **Verify** | AI cross-references evidence and delivers a verdict |
| 📊 **Results** | Interactive table with status, confidence & corrections |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    STREAMLIT UI (app.py)                 │
│   ┌─────────┐   ┌──────────┐   ┌───────┐   ┌────────┐  │
│   │ Upload  │──▶│ Progress │──▶│ Table │──▶│  CSV   │  │
│   │  Zone   │   │   Bar    │   │Results│   │Download│  │
│   └─────────┘   └──────────┘   └───────┘   └────────┘  │
└────────┬────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────────┐
│  pdf_reader.py  │     │  claim_extractor.py   │
│  ───────────── │     │  ──────────────────   │
│  PyMuPDF       │────▶│  Gemini 2.5 Flash     │
│  Text Extract  │     │  JSON claim parsing   │
└─────────────────┘     └──────────┬───────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    ▼                              ▼
          ┌──────────────┐              ┌──────────────────┐
          │  search.py   │              │   verifier.py    │
          │  ──────────  │              │   ────────────   │
          │  Tavily API  │─────────────▶│  Gemini 2.5 Flash│
          │  5 sources   │  evidence    │  Verdict + Score │
          └──────────────┘              └──────────────────┘
```

---

## ✨ Features

### Core Pipeline
- **📄 PDF Text Extraction** — Reads any PDF using PyMuPDF, handles corrupted files, empty docs, and image-only PDFs gracefully
- **🧠 AI Claim Extraction** — Gemini isolates up to 20 verifiable factual claims, filtering out opinions and marketing fluff
- **🌐 Live Web Evidence** — Tavily searches the web for up to 5 evidence sources per claim
- **⚖️ AI Verification** — Cross-references each claim against evidence, returning a structured verdict

### Verdicts
| Status | Meaning |
|--------|---------|
| ✅ **Verified** | Fully supported by evidence |
| ⚠️ **Inaccurate** | Partially correct — wrong numbers, dates, or outdated info |
| ❌ **False** | Directly contradicted by evidence or unsupported |

### Dashboard
- **Summary Cards** — At-a-glance totals for each verdict category
- **Interactive Table** — Sortable, with confidence shown as progress bars
- **CSV Export** — One-click download of all results
- **Real-time Progress** — Live progress bar and status text during processing
- **Error Handling** — Graceful per-claim error recovery; the pipeline never crashes mid-run

---

## 🛠 Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Streamlit | Interactive web dashboard |
| **LLM** | Google Gemini 2.5 Flash | Claim extraction & verification |
| **Search** | Tavily Search API | Real-time web evidence retrieval |
| **PDF Parsing** | PyMuPDF (fitz) | Fast, reliable text extraction |
| **Data** | Pandas | Results table & CSV export |
| **Config** | python-dotenv | Secure API key management |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+** installed
- A **Google Gemini API key** — [get one free from Google AI Studio](https://aistudio.google.com/apikey)
- A **Tavily API key** — [get one free from Tavily](https://tavily.com)

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/fact-check-agent.git
cd fact-check-agent
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

Copy the example environment file and fill in your keys:

```bash
cp .env.example .env
```

Then edit `.env` with your actual API keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

### 5. Run the app

```bash
python -m streamlit run app.py
```

The app will open at **http://localhost:8501** in your browser.

---

## 📁 Project Structure

```
fact-check-agent/
│
├── app.py                        # Streamlit dashboard — main entry point
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
├── .env                          # API keys (not tracked by git)
├── .gitignore                    # Git ignore rules
├── README.md                     # Project documentation
│
├── utils/
│   ├── __init__.py               # Package initializer
│   ├── pdf_reader.py             # PDF → plain text extraction (PyMuPDF)
│   ├── claim_extractor.py        # Text → list of factual claims (Gemini)
│   ├── search.py                 # Claim → web evidence (Tavily)
│   └── verifier.py               # Claim + evidence → verdict (Gemini)
│
├── test_claim_extractor.py       # Unit tests for claim extraction
├── test_search.py                # Unit tests for web search
└── test_verifier.py              # Unit tests for verification
```

---

## ⚙ How It Works

```
1. USER uploads a PDF
        │
        ▼
2. extract_text_from_pdf()    →  Raw text string
        │
        ▼
3. extract_claims(text)       →  ["claim1", "claim2", ...]
        │
        ▼
4. For EACH claim:
   ├── search_claim(claim)    →  [{ title, url, content }, ...]
   └── verify_claim(claim,    →  { status, confidence,
         evidence)                  reason, correct_fact }
        │
        ▼
5. Results displayed in an interactive Streamlit table
   with summary stats and CSV download
```

### Module Details

| Module | Input | Output | API Used |
|--------|-------|--------|----------|
| `pdf_reader.py` | Streamlit `UploadedFile` | `str` (extracted text) | — |
| `claim_extractor.py` | `str` (text) | `list[str]` (claims) | Gemini 2.5 Flash |
| `search.py` | `str` (single claim) | `list[dict]` (evidence) | Tavily Search |
| `verifier.py` | `str` + `list[dict]` | `dict` (verdict) | Gemini 2.5 Flash |

---

## ⚙️ Configuration

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | ✅ Yes | Google Gemini API key for claim extraction and verification |
| `TAVILY_API_KEY` | ✅ Yes | Tavily API key for web evidence search |

Both keys should be placed in a `.env` file at the project root. The `.gitignore` ensures they are never committed.

---

## 📝 Assessment Submission

| Resource | Link |
|----------|------|
| **Deployed App** | `https://your-streamlit-app.streamlit.app` |
| **GitHub Repository** | `https://github.com/YOUR_USERNAME/fact-check-agent` |
| **Demo Video** | _Add demo video link here_ |

---

## 👤 Author

**Adarsh Vij**

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. **Fork** this repository
2. **Create** a feature branch: `git checkout -b feature/my-feature`
3. **Commit** your changes: `git commit -m "Add my feature"`
4. **Push** to the branch: `git push origin feature/my-feature`
5. **Open** a Pull Request

---

<div align="center">

**Built with ❤️ using Streamlit, Google Gemini & Tavily**

⭐ Star this repo if you found it useful!

</div>
