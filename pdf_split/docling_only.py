from __future__ import annotations

from pathlib import Path

from .console import ConsoleLogger
from .docling import MarkdownExporter
from .paths import ProjectPaths


class DoclingOnlyProcessor:
    def __init__(self, paths: ProjectPaths, logger: ConsoleLogger, markdown_exporter: MarkdownExporter) -> None:
        self.paths = paths
        self.logger = logger
        self.markdown_exporter = markdown_exporter

    def process(self, pdf_files: list[Path], start_message: str = "Gerando Markdown com Docling sem dividir os PDFs.") -> int:
        self.logger.log(start_message)
        error_count = 0

        for pdf_file in pdf_files:
            markdown_path = self.paths.target / f"{pdf_file.stem}.md"
            try:
                message = self.markdown_exporter.export(pdf_file, markdown_path)
            except Exception as exc:
                error_count += 1
                self.logger.log(f"{pdf_file.name}: falha ao gerar Markdown Docling ({exc})")
                continue

            self.logger.log(message)

        return error_count
