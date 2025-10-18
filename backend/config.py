"""Configuration for backend.
Default is local-first (no remote/paid LLMs).
"""
import os

USE_REMOTE_LLM = os.getenv("USE_REMOTE_LLM", "false").lower() in ("1", "true", "yes")
MODEL_NAME = os.getenv("MODEL_NAME", "Salesforce/codet5-small")
BACKEND_HOST = os.getenv("BACKEND_HOST", "127.0.0.1")
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))

# Safety: do not enable remote LLMs without explicit opt-in and credential config
if USE_REMOTE_LLM:
    # remote LLMs are intentionally disabled by default; require explicit approval
    pass
