from __future__ import annotations

from .constants import DEFAULT_USE_VENDOR, PROJECT_PATHS
from .paths import VendorPathLoader


def bootstrap_vendor_path() -> None:
    VendorPathLoader.load(PROJECT_PATHS.vendor, DEFAULT_USE_VENDOR)
