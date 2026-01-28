import re

# Common CV section headers
SECTION_PATTERNS = [
    r'(?i)(education|school education)',
    r'(?i)(work experience|experience|employment)',
    r'(?i)(skills|hard skills|soft skills|technical skills)',
    r'(?i)(languages?)',
    r'(?i)(hobbies?|interests?)',
    r'(?i)(projects?|portfolio)',
    r'(?i)(certifications?|courses?)',
    r'(?i)(summary|profile|objective)',
    r'(?i)(contact|personal info)',
]


def chunk_cv_by_sections(text: str) -> list[dict]:
    """
    Split CV text into meaningful sections.
    Returns list of chunks with section metadata.
    """
    chunks = []

    # Find all section headers and their positions
    section_markers = []
    for pattern in SECTION_PATTERNS:
        for match in re.finditer(pattern, text):
            section_markers.append({
                'start': match.start(),
                'name': match.group().strip().upper()
            })

    # Sort by position
    section_markers.sort(key=lambda x: x['start'])

    # If no sections found, return whole text as one chunk
    if not section_markers:
        return [{'section': 'FULL_CV', 'text': text.strip()}]

    # Extract text between sections
    for i, marker in enumerate(section_markers):
        start = marker['start']
        end = section_markers[i + 1]['start'] if i + 1 < len(section_markers) else len(text)

        section_text = text[start:end].strip()

        # Only add non-empty chunks with meaningful content (>50 chars)
        if len(section_text) > 50:
            chunks.append({
                'section': marker['name'],
                'text': section_text
            })

    # If chunks are too small, merge them
    if len(chunks) == 0:
        return [{'section': 'FULL_CV', 'text': text.strip()}]

    return chunks
