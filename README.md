# AI-Powered Resume Analyzer

Upload a resume, paste a job description, and get a match score, missing skills,
structure checks and optional AI-written suggestions.

**Stack:** Python, Streamlit, scikit-learn (TF-IDF + cosine similarity), Gemini API

## Run locally

    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env           # Windows: copy .env.example .env
    streamlit run app.py

Add a key from Google AI Studio to `.env` for AI feedback. Everything else works without it.
Run tests with `pytest`.

## How the score works

60% skill coverage, 20% text similarity, 20% resume structure.
If the job names no listed skill, it is 50% similarity and 50% structure.

## Limitations

- Skills come from a fixed list in `analyzer.py`.
- Scanned (image-only) resumes are not supported.
- The score is a heuristic, not an actual ATS result.
- AI feedback sends your text to Google; free-tier data may be used to improve its products.
