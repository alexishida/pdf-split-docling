from __future__ import annotations

import re
from pathlib import Path

from .console import ConsoleLogger
from .paths import ProjectPaths


class HtmlDoclingProcessor:
    def __init__(self, paths: ProjectPaths, logger: ConsoleLogger) -> None:
        self.paths = paths
        self.logger = logger

    def process(self, html_files: list[Path]) -> int:
        self.logger.log("Gerando Markdown com Docling dos HTMLs em originais.")
        error_count = 0

        for html_file in html_files:
            markdown_path = self.paths.target / f"{html_file.stem}.md"
            try:
                self._export(html_file, markdown_path)
            except Exception as exc:
                error_count += 1
                self.logger.log(f"{html_file.name}: falha ao gerar Markdown ({exc})")

        return error_count

    def _export(self, html_path: Path, markdown_path: Path) -> None:
        try:
            from docling.datamodel.base_models import InputFormat
            from docling.document_converter import DocumentConverter, HTMLFormatOption
        except ImportError as exc:
            raise RuntimeError(
                "Docling nao esta disponivel. Instale com: pip install docling"
            ) from exc

        self.logger.log(f"{html_path.name}: convertendo com Docling...")
        converter = DocumentConverter(
            format_options={InputFormat.HTML: HTMLFormatOption()}
        )
        result = converter.convert(str(html_path))
        markdown = _sanitize_markdown(result.document.export_to_markdown())
        markdown_path.parent.mkdir(parents=True, exist_ok=True)
        markdown_path.write_text(markdown, encoding="utf-8")
        self.logger.log(
            f"{html_path.name}: Markdown concluido em {markdown_path.name} ({len(markdown)} caracteres)."
        )


def _sanitize_markdown(markdown: str) -> str:
    cleaned = re.sub(r"(?m)^[ \t]*<!-- image -->[ \t]*\r?\n?", "", markdown)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip() + "\n" if cleaned.strip() else ""
