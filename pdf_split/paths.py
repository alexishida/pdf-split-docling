from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    source: Path
    target: Path
    vendor: Path
    hf_cache: Path
    docling_models: Path

    @classmethod
    def from_root(cls, root: Path) -> ProjectPaths:
        root = root.resolve()
        return cls(
            root=root,
            source=root / "originais",
            target=root / "convertidos",
            vendor=root / ".vendor",
            hf_cache=root / ".hf_cache",
            docling_models=root / ".docling_models",
        )


class VendorPathLoader:
    @staticmethod
    def load(vendor_dir: Path, default_enabled: bool) -> None:
        use_vendor_dir = os.environ.get("PDF_SPLIT_USE_VENDOR", "1" if default_enabled else "0")
        use_vendor_dir = use_vendor_dir.strip().lower()

        if vendor_dir.exists() and use_vendor_dir not in {"0", "false", "no"}:
            vendor_path = str(vendor_dir)
            if vendor_path not in sys.path:
                sys.path.append(vendor_path)
