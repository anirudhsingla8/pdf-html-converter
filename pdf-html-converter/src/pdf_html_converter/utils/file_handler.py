"""File handling utilities"""
import os
import shutil
from pathlib import Path
from typing import List, Optional

def ensure_directory(path: Path) -> Path:
    """Ensure directory exists, create if not"""
    path.mkdir(parents=True, exist_ok=True)
    return path

def get_file_extension(filename: str) -> str:
    """Get file extension"""
    return Path(filename).suffix.lower()

def is_valid_pdf(filepath: str) -> bool:
    """Check if file is a valid PDF"""
    return os.path.exists(filepath) and get_file_extension(filepath) == '.pdf'

def is_valid_html(filepath: str) -> bool:
    """Check if file is a valid HTML file"""
    return os.path.exists(filepath) and get_file_extension(filepath) in ['.html', '.htm']

def clean_filename(filename: str) -> str:
    """Clean filename for safe usage"""
    # Remove invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename

def batch_find_files(directory: str, extension: str) -> List[str]:
    """Find all files with given extension in directory"""
    directory_path = Path(directory)
    if not directory_path.exists():
        return []
    
    pattern = f"*.{extension.lstrip('.')}"
    return [str(f) for f in directory_path.glob(pattern)]
