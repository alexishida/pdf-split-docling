from __future__ import annotations

import os
from pathlib import Path

from .paths import ProjectPaths


PROJECT_PATHS = ProjectPaths.from_root(Path(__file__).resolve().parent.parent)
PROJECT_DIR = PROJECT_PATHS.root
SOURCE_DIR = PROJECT_PATHS.source
TARGET_DIR = PROJECT_PATHS.target
VENDOR_DIR = PROJECT_PATHS.vendor
HF_CACHE_DIR = PROJECT_PATHS.hf_cache
DOCLING_MODELS_DIR = PROJECT_PATHS.docling_models

DEFAULT_LIMIT_TEXT = "50MB"
DEFAULT_USE_VENDOR = os.name == "nt"
DEFAULT_DOCLING_DEVICE = os.environ.get("PDF_SPLIT_DOCLING_DEVICE", "auto").strip().lower()
