from __future__ import annotations

from dataclasses import dataclass

from .paths import ProjectPaths


@dataclass(frozen=True)
class SizeLimit:
    size_bytes: int
    display: str


@dataclass(frozen=True)
class AppConfig:
    docling: bool
    docling_only: bool
    docling_converted: bool
    docling_html: bool
    html_to_pdf_mode: bool
    merge: bool
    merge_converted: bool
    docling_device: str
    docling_ocr: bool
    limit: SizeLimit
    paths: ProjectPaths


@dataclass
class SplitResult:
    messages: list[str]
    error_count: int = 0


@dataclass(frozen=True)
class TorchRuntimeDetails:
    torch_version: str
    cuda_version: str | None
    cuda_available: bool
    device_name: str | None
