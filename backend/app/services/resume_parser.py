import io
import os
import re
import uuid
from pathlib import Path
from typing import Any, Dict, List, Tuple

import fitz  # PyMuPDF
import pdfplumber
from docx import Document

from app.core.config import get_settings

settings = get_settings()

KNOWN_TECHNICAL_SKILLS = [
    "python", "java", "c++", "c", "c#", "javascript", "typescript", "react", "next.js", "nextjs",
    "node.js", "nodejs", "express", "fastapi", "django", "flask", "spring boot", "html", "css",
    "tailwind css", "bootstrap", "sql", "postgresql", "mysql", "mongodb", "redis", "sqlite",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras", "opencv", "nlp",
    "langchain", "llm", "machine learning", "deep learning", "data science", "data visualization",
    "matplotlib", "seaborn", "power bi", "tableau", "excel", "statistics", "probability",
    "docker", "kubernetes", "aws", "azure", "gcp", "linux", "git", "github", "ci/cd",
    "terraform", "cybersecurity", "network security", "penetration testing", "owasp", "wireshark",
    "figma", "ui/ux", "wireframing", "prototyping", "rest api", "graphql", "microservices",
]

KNOWN_SOFT_SKILLS = [
    "communication", "teamwork", "leadership", "problem solving", "critical thinking",
    "adaptability", "time management", "collaboration", "presentation", "analytical thinking",
    "creativity", "mentoring", "agile", "project management", "attention to detail",
]

SECTION_HEADERS = {
    "education": ["education", "academic background", "academics", "qualification"],
    "skills": ["skills", "technical skills", "core competencies", "technologies", "tech stack"],
    "projects": ["projects", "academic projects", "personal projects", "key projects"],
    "experience": ["experience", "work experience", "internship", "internships", "employment"],
    "certifications": ["certifications", "certificates", "licenses", "courses"],
    "achievements": ["achievements", "awards", "honors", "accomplishments", "publications"],
}


def ensure_storage_dir() -> Path:
    storage_dir = Path(settings.RESUME_STORAGE_DIR)
    storage_dir.mkdir(parents=True, exist_ok=True)
    return storage_dir


def save_private_resume_file(file_bytes: bytes, original_filename: str) -> Tuple[str, str]:
    """Saves uploaded resume in private storage directory with randomized UUID filename."""
    storage_dir = ensure_storage_dir()
    ext = Path(original_filename).suffix.lower()
    stored_filename = f"{uuid.uuid4().hex}{ext}"
    target_path = (storage_dir / stored_filename).resolve()
    target_path.write_bytes(file_bytes)
    return stored_filename, str(target_path)


def delete_private_resume_file(storage_path: str) -> None:
    try:
        path = Path(storage_path)
        if path.exists() and path.is_file():
            os.remove(path)
    except Exception:
        pass


def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts: List[str] = []
    try:
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            for page in doc:
                page_text = page.get_text("text") or ""
                if page_text.strip():
                    text_parts.append(page_text)
    except Exception:
        text_parts = []

    combined = "\n".join(text_parts).strip()
    if len(combined) >= 50:
        return combined

    # Fallback to pdfplumber for complex layouts
    try:
        plumber_parts: List[str] = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                pt = page.extract_text() or ""
                if pt.strip():
                    plumber_parts.append(pt)
        return "\n".join(plumber_parts).strip()
    except Exception:
        return combined


def extract_text_from_docx(file_bytes: bytes) -> str:
    doc = Document(io.BytesIO(file_bytes))
    lines: List[str] = []
    for para in doc.paragraphs:
        if para.text.strip():
            lines.append(para.text.strip())
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                lines.append(row_text)
    return "\n".join(lines).strip()


def extract_resume_text(file_bytes: bytes, filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    if ext == ".docx":
        return extract_text_from_docx(file_bytes)
    raise ValueError("Unsupported file format. Only PDF and DOCX are supported.")


def parse_resume_sections(text: str) -> Dict[str, Any]:
    """Deterministically extracts personal details, sections, and detected skills from resume text."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    lower_text = text.lower()

    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phone_match = re.search(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4,5}", text)
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_-]+)", text, re.IGNORECASE)
    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_.-]+", text, re.IGNORECASE)

    personal_details = {
        "name_guess": lines[0] if lines else None,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
        "github": github_match.group(0) if github_match else None,
        "linkedin": linkedin_match.group(0) if linkedin_match else None,
    }

    # Bucket lines by recognized section headers
    sections: Dict[str, List[str]] = {k: [] for k in SECTION_HEADERS}
    current_section: str = ""
    for line in lines:
        norm = re.sub(r"[:\-_|•]", "", line).strip().lower()
        matched_section = None
        if len(norm) <= 40:
            for sec_key, aliases in SECTION_HEADERS.items():
                if norm in aliases or any(norm.startswith(alias) and len(norm) <= len(alias) + 8 for alias in aliases):
                    matched_section = sec_key
                    break
        if matched_section:
            current_section = matched_section
            continue
        if current_section:
            sections[current_section].append(line)

    tech_found = []
    for skill in KNOWN_TECHNICAL_SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lower_text):
            tech_found.append(skill.title() if len(skill) > 3 else skill.upper())

    soft_found = []
    for skill in KNOWN_SOFT_SKILLS:
        if skill in lower_text:
            soft_found.append(skill.title())

    return {
        "personal_details": personal_details,
        "education": sections["education"][:15],
        "skills": list(dict.fromkeys(tech_found + soft_found)),
        "technical_skills": list(dict.fromkeys(tech_found)),
        "soft_skills": list(dict.fromkeys(soft_found)),
        "projects": sections["projects"][:25],
        "experience": sections["experience"][:25],
        "certifications": sections["certifications"][:15],
        "achievements": sections["achievements"][:15],
        "word_count": len(text.split()),
        "line_count": len(lines),
    }


def build_factual_improved_resume_docx(
    candidate_name: str,
    extracted_text: str,
    parsed_sections: Dict[str, Any],
    improved_draft: str,
) -> bytes:
    """Builds a clean ATS-friendly DOCX resume preserving only factual user content."""
    doc = Document()
    doc.add_heading(candidate_name or "Candidate Resume", level=0)

    personal = parsed_sections.get("personal_details", {})
    contact_parts = [
        p for p in [personal.get("email"), personal.get("phone"), personal.get("linkedin"), personal.get("github")] if p
    ]
    if contact_parts:
        doc.add_paragraph(" | ".join(contact_parts))

    body_text = improved_draft.strip() if improved_draft and improved_draft.strip() else extracted_text
    for line in body_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.isupper() and len(stripped) < 45:
            doc.add_heading(stripped.title(), level=1)
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=1)
        elif stripped.startswith("# "):
            doc.add_heading(stripped[2:].strip(), level=1)
        elif stripped.startswith(("- ", "* ", "• ")):
            doc.add_paragraph(stripped[2:].strip(), style="List Bullet")
        else:
            doc.add_paragraph(stripped)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
