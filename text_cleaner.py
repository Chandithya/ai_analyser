"""Module 2 (part 2): clean and normalise resume text.

Also removes personal contact details (email, phone, links) so they can
never influence the score - part of the Responsible AI rules.
"""
import re

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
URL_RE = re.compile(r"(https?://\S+|www\.\S+|linkedin\.com/\S+|github\.com/\S+)")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{8,}\d)")

# characters we KEEP: letters, digits, and + # . / - (for C++, C#, .NET, CI/CD, scikit-learn)
DISALLOWED_RE = re.compile(r"[^a-z0-9+#./\-\s]")


def remove_personal_info(text: str) -> str:
    """Strip emails, URLs and phone numbers."""
    text = EMAIL_RE.sub(" ", text)
    text = URL_RE.sub(" ", text)
    text = PHONE_RE.sub(" ", text)
    return text


def clean_text(text: str) -> str:
    """Lowercase, remove personal info/symbols, collapse whitespace.

    Keeps technical symbols such as C++, C#, .NET.
    """
    if not text:
        return ""
    text = remove_personal_info(text)
    text = text.lower()
    text = DISALLOWED_RE.sub(" ", text)
    # remove stray dots/dashes/slashes that stand alone or trail a word ("python." -> "python")
    text = re.sub(r"(?<=\w)[.\-/]+(?=\s|$)", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text
