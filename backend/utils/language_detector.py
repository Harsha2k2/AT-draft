"""Very small language detector used by the MVP backend."""
from typing import Optional
import re


def detect_language(filename: Optional[str] = None, code: Optional[str] = None) -> str:
    """Detect a language by filename extension or by simple code heuristics.

    Returns: 'python', 'java', 'javascript', or 'unknown'
    """
    if filename:
        ext = filename.rsplit('.', 1)[-1].lower()
        if ext in ("py", "pyw"):
            return "python"
        if ext in ("java",):
            return "java"
        if ext in ("js", "jsx", "ts", "tsx"):
            return "javascript"

    if code:
        # naive heuristics
        if re.search(r'^\s*def\s+\w+\s*\(', code, re.M):
            return "python"
        if re.search(r'\bSystem\.out\.println\b|\bpublic static void main\b', code):
            return "java"
        if re.search(r'\bconsole\.log\b|\bfunction\s+\w+\s*\(', code):
            return "javascript"

    return "unknown"
