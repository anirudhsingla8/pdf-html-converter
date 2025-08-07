"""Configuration settings for PDF-HTML converter"""
import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent.parent.parent.parent
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"

# Ensure directories exist
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# Default conversion options
PDF_TO_HTML_OPTIONS = {
    'extract_images': True,
    'maintain_layout': True,
    'include_fonts': True
}

HTML_TO_PDF_OPTIONS = {
    'page-size': 'A4',
    'margin-top': '0.75in',
    'margin-right': '0.75in',
    'margin-bottom': '0.75in',
    'margin-left': '0.75in',
    'encoding': "UTF-8",
    'no-outline': None,
    'enable-local-file-access': None
}

QUALITY_PRESETS = {
    'draft': {
        'page-size': 'A4',
        'dpi': 96,
        'image-quality': 50,
        'margin-top': '0.5in',
    },
    'standard': {
        'page-size': 'A4',
        'dpi': 150,
        'image-quality': 75,
        'margin-top': '0.75in',
    },
    'high': {
        'page-size': 'A4',
        'dpi': 300,
        'image-quality': 100,
        'margin-top': '0.75in',
        'print-media-type': None,
    }
}
