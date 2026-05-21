from __future__ import annotations

import shutil
from pathlib import Path

from pypdf import PdfReader

from .console import ConsoleLogger
from .docling import MarkdownExporter
from .models import SizeLimit, SplitResult
from .paths import ProjectPaths
from .pdf_chunks import PdfChunkPlanner, PdfChunkSizer


class PdfSplitter:
    def __init__(
        self,
        paths: ProjectPaths,
        logger: ConsoleLogger,
        limit: SizeLimit,
        markdown_exporter: MarkdownExporter | None,
    ) -> None:
        self.paths = paths
        self.logger = logger
        self.limit = limit
        self.markdown_exporter = markdown_exporter

    def split(self, pdf_path: Path) -> SplitResult:
        reader = PdfReader(str(pdf_path))
        total_pages = len(reader.pages)
        file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
        result = SplitResult(messages=[])

        self.logger.log(f"Iniciando {pdf_path.name} ({total_pages} paginas, {file_size_mb:.2f} MB).")

        if total_pages == 0:
            result.messages.append(f"{pdf_path.name}: arquivo sem paginas, ignorado.")
            return result

        if pdf_path.stat().st_size <= self.limit.size_bytes:
            self._copy_small_pdf(pdf_path, total_pages, result)
            return result

        self._split_large_pdf(pdf_path, reader, total_pages, result)
        return result

    def _copy_small_pdf(self, pdf_path: Path, total_pages: int, result: SplitResult) -> None:
        output_name = f"{pdf_path.stem}_1.pdf"
        output_path = self.paths.target / output_name
        shutil.copy2(pdf_path, output_path)

        written_mb = output_path.stat().st_size / (1024 * 1024)
        result.messages.append(f"{pdf_path.name} -> {output_name} ({total_pages} paginas, {written_mb:.2f} MB)")
        self._export_markdown_if_needed(output_path, output_name, result)

        self.logger.log(f"{pdf_path.name}: arquivo ja esta abaixo do limite, copia direta realizada.")
        self.logger.log(f"Finalizado {pdf_path.name}.")

    def _split_large_pdf(
        self,
        pdf_path: Path,
        reader: PdfReader,
        total_pages: int,
        result: SplitResult,
    ) -> None:
        base_name = pdf_path.stem
        page_index = 0
        part_number = 1
        last_progress_page = 0
        progress_prefix = f"{pdf_path.name}: dividindo paginas"
        sizer = PdfChunkSizer(reader)
        planner = PdfChunkPlanner(sizer, self.limit.size_bytes)

        self.logger.show_progress(progress_prefix, 0, total_pages, "analisando o primeiro corte")
        try:
            while page_index < total_pages:
                chunk_start = page_index

                def update_progress(candidate_end: int, *, chunk_start: int = chunk_start) -> None:
                    candidate_page = max(chunk_start + 1, min(candidate_end, total_pages))
                    self.logger.show_progress(
                        progress_prefix,
                        last_progress_page,
                        total_pages,
                        f"analisando corte ate a pagina {candidate_page}",
                    )

                chunk_end, chunk_size = planner.find_end(
                    chunk_start,
                    total_pages,
                    progress_callback=update_progress,
                )
                page_index = chunk_end
                if page_index != last_progress_page:
                    self.logger.show_progress(progress_prefix, page_index, total_pages)
                    last_progress_page = page_index

                if chunk_size > self.limit.size_bytes:
                    result.messages.append(
                        f"{pdf_path.name}: pagina {page_index} sozinha passou de {self.limit.display}; "
                        "o arquivo foi salvo acima do limite porque nao ha como quebrar uma pagina."
                    )

                output_name = f"{base_name}_{part_number}.pdf"
                output_path = self.paths.target / output_name
                first_page = chunk_start + 1
                last_page = chunk_end

                self.logger.log(
                    f"{pdf_path.name}: gerando parte {part_number} com paginas {first_page}-{last_page} "
                    f"({chunk_end - chunk_start} paginas)."
                )
                written_size = sizer.write(chunk_start, chunk_end, output_path)
                written_mb = written_size / (1024 * 1024)
                result.messages.append(
                    f"{pdf_path.name} -> {output_name} ({chunk_end - chunk_start} paginas, {written_mb:.2f} MB)"
                )
                self._export_markdown_if_needed(output_path, output_name, result)

                part_number += 1
        finally:
            self.logger.finish_progress()

        self.logger.log(f"Finalizado {pdf_path.name}.")

    def _export_markdown_if_needed(self, output_path: Path, output_name: str, result: SplitResult) -> None:
        if self.markdown_exporter is None:
            return

        try:
            result.messages.append(self.markdown_exporter.export(output_path))
        except Exception as exc:
            result.error_count += 1
            result.messages.append(f"{output_name}: falha ao gerar Markdown Docling ({exc})")


class PdfFileFinder:
    def __init__(self, source_dir: Path) -> None:
        self.source_dir = source_dir

    def find(self) -> list[Path]:
        return sorted(
            path
            for path in self.source_dir.iterdir()
            if path.is_file() and path.suffix.lower() == ".pdf"
        )
