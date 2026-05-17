import re
from typing import List


def clean_text(text: str) -> str:
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = text.strip()
    return text


def normalize_whitespace(text: str) -> str:
    return ' '.join(text.split())


def find_clause_boundaries(text: str) -> List[int]:
    patterns = [
        r'\n\s*(?:Section|SECTION|Clause|CLAUSE|Article|ARTICLE)\s+\d+',
        r'\n\s*\d+\.\s+[A-Z]',
        r'\n\s*\d+\)\s+[A-Z]',
        r'\n\s*[A-Z][A-Z\s]{10,}\n',
        r'\n\s*[-=_]{5,}\s*\n',
    ]

    boundaries = [0]

    for pattern in patterns:
        for match in re.finditer(pattern, text):
            pos = match.start()
            if pos not in boundaries:
                boundaries.append(pos)

    boundaries.sort()
    return boundaries


def extract_section_reference(text: str) -> str | None:
    patterns = [
        r'(?:Section|SECTION|Clause|CLAUSE|Article|ARTICLE)\s+[\d.]+',
        r'\d+\.\d+',
        r'\d+\)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text[:200])
        if match:
            return match.group(0)

    return None
