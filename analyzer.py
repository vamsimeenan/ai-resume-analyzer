"""Resume parsing and scoring logic (no UI code here)."""
import io
import re

from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# canonical skill -> accepted spellings
SKILLS = {
    "Python": ["python"], "Java": ["java"], "C++": ["c++"],
    "JavaScript": ["javascript"], "TypeScript": ["typescript"],
    "SQL": ["sql", "mysql", "postgresql"], "HTML": ["html", "html5"],
    "CSS": ["css", "css3"], "React": ["react", "react.js", "reactjs"],
    "Node.js": ["node.js", "nodejs"], "Flask": ["flask"], "Git": ["git"],
    "Docker": ["docker"], "AWS": ["aws"], "REST APIs": ["rest api", "rest apis"],
    "Machine Learning": ["machine learning"], "Deep Learning": ["deep learning"],
    "NLP": ["nlp", "natural language processing"],
    "Generative AI": ["generative ai", "genai", "llm", "llms"],
    "Pandas": ["pandas"], "NumPy": ["numpy"], "scikit-learn": ["scikit-learn", "sklearn"],
    "TensorFlow": ["tensorflow"], "Power BI": ["power bi"], "Excel": ["excel"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Arduino": ["arduino"], "ESP32": ["esp32"], "IoT": ["iot", "internet of things"],
    "Embedded Systems": ["embedded systems"], "MATLAB": ["matlab"],
}
SECTIONS = {
    "Education": ["education"],
    "Skills": ["skills", "technical skills"],
    "Projects": ["projects", "academic projects"],
    "Experience": ["experience", "internships", "work experience"],
}


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        lines += [c.text for t in doc.tables for r in t.rows for c in r.cells]
        return "\n".join(lines)
    raise ValueError("Upload a PDF or DOCX file.")


def find_skills(text: str) -> set:
    text = re.sub(r"\s+", " ", text.lower())
    return {
        skill for skill, names in SKILLS.items()
        if any(re.search(rf"(?<![\w+]){re.escape(n)}(?![\w+])", text) for n in names)
    }


def similarity(resume: str, job: str) -> float:
    try:
        m = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([resume, job])
    except ValueError:  # no usable words
        return 0.0
    return float(cosine_similarity(m[0], m[1])[0][0])


def check_resume(text: str) -> dict:
    lines = {line.strip().lower().rstrip(":") for line in text.splitlines()}
    return {
        **{f"{s} section": any(n in lines for n in names) for s, names in SECTIONS.items()},
        "Email address": bool(re.search(r"[\w.+-]+@[\w-]+\.\w+", text)),
        "Phone number": bool(re.search(r"\+?\d[\d\s-]{8,}\d", text)),
        "Numbers that show impact": bool(re.search(r"\d+\s?%|\b\d+\+", text)),
    }


def analyze(resume: str, job: str) -> dict:
    wanted, have = find_skills(job), find_skills(resume)
    checks = check_resume(resume)
    text_score = similarity(resume, job)
    structure = sum(checks.values()) / len(checks)
    if wanted:
        coverage = len(wanted & have) / len(wanted)
        score = 0.6 * coverage + 0.2 * text_score + 0.2 * structure
    else:  # job text names no known skills
        score = 0.5 * text_score + 0.5 * structure
    return {
        "score": round(score * 100),
        "similarity": round(text_score * 100),
        "matched": sorted(wanted & have),
        "missing": sorted(wanted - have),
        "checks": checks,
    }
