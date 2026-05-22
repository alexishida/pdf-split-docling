from __future__ import annotations

from .cli import CliParser
from .console import ConsoleLogger
from .constants import PROJECT_PATHS
from .docling import DoclingConverterFactory, MarkdownExporter
from .docling_only import DoclingOnlyProcessor
from .html_docling import HtmlDoclingProcessor
from .models import AppConfig
from .splitter import PdfFileFinder, PdfSplitter


class PdfSplitApplication:
    def __init__(self, config: AppConfig, logger: ConsoleLogger) -> None:
        self.config = config
        self.logger = logger

    def run(self) -> int:
        self.config.paths.target.mkdir(exist_ok=True)
        before_md = set(self.config.paths.target.glob("*.md")) if self.config.merge else set()

        result = self._dispatch()

        if self.config.merge and result == 0:
            new_md = sorted(set(self.config.paths.target.glob("*.md")) - before_md)
            if new_md:
                self._merge_and_replace(new_md)

        return result

    def _dispatch(self) -> int:
        if self.config.docling_converted:
            return self._run_docling_for_converted_files()
        if self.config.docling_html:
            return self._run_docling_for_html_files()
        if self.config.html_to_pdf_mode:
            return self._run_html_to_pdf()
        if self.config.merge_converted:
            return self._run_merge_converted()
        return self._run_pdf_flow()

    def _run_pdf_flow(self) -> int:
        if not self.config.paths.source.exists():
            self.logger.log(f"Pasta nao encontrada: {self.config.paths.source}")
            return 1

        pdf_files = PdfFileFinder(self.config.paths.source).find()
        if not pdf_files:
            self.logger.log(f"Nenhum PDF encontrado em: {self.config.paths.source}")
            return 0

        self.logger.log(f"Foram encontrados {len(pdf_files)} PDF(s) em {self.config.paths.source}.")

        markdown_exporter = self._prepare_markdown_exporter()
        if self._needs_docling() and markdown_exporter is None:
            return 1

        if self.config.docling_only:
            error_count = DoclingOnlyProcessor(
                paths=self.config.paths,
                logger=self.logger,
                markdown_exporter=markdown_exporter,
            ).process(pdf_files, "Gerando Markdown com Docling dos PDFs originais, sem dividir.")
            self.logger.log(f"Concluido. Arquivos Markdown gerados em: {self.config.paths.target}")
            return 1 if error_count else 0

        splitter = PdfSplitter(
            paths=self.config.paths,
            logger=self.logger,
            limit=self.config.limit,
            markdown_exporter=markdown_exporter,
        )

        self.logger.log(f"Processando arquivos com limite de {self.config.limit.display} por parte...")
        error_count = 0

        for pdf_file in pdf_files:
            split_result = splitter.split(pdf_file)
            error_count += split_result.error_count
            for message in split_result.messages:
                self.logger.log(message)

        self.logger.log(f"Concluido. Arquivos gerados em: {self.config.paths.target}")
        return 1 if error_count else 0

    def _run_merge_converted(self) -> int:
        md_files = sorted(self.config.paths.target.glob("*.md"))
        if not md_files:
            self.logger.log(f"Nenhum arquivo .md encontrado em: {self.config.paths.target}")
            return 0

        self.logger.log(f"Foram encontrados {len(md_files)} arquivo(s) .md em {self.config.paths.target}.")
        self._merge_and_replace(md_files)
        return 0

    def _merge_and_replace(self, md_files: list) -> None:
        from pathlib import Path

        parts = []
        for md_file in md_files:
            content = Path(md_file).read_text(encoding="utf-8").strip()
            if content:
                parts.append(f"## {md_file.stem}\n\n{content}")

        merged = "\n\n---\n\n".join(parts) + "\n"
        output = self.config.paths.target / "merged.md"
        output.write_text(merged, encoding="utf-8")

        for md_file in md_files:
            md_file.unlink()

        self.logger.log(f"Arquivos .md combinados em: {output.name} ({len(merged)} caracteres).")

    def _run_docling_for_converted_files(self) -> int:
        pdf_files = PdfFileFinder(self.config.paths.target).find()
        if not pdf_files:
            self.logger.log(f"Nenhum PDF encontrado em: {self.config.paths.target}")
            return 0

        self.logger.log(f"Foram encontrados {len(pdf_files)} PDF(s) em {self.config.paths.target}.")

        markdown_exporter = self._prepare_markdown_exporter()
        if markdown_exporter is None:
            return 1

        error_count = DoclingOnlyProcessor(
            paths=self.config.paths,
            logger=self.logger,
            markdown_exporter=markdown_exporter,
        ).process(pdf_files, "Gerando Markdown com Docling dos PDFs ja convertidos.")
        self.logger.log(f"Concluido. Arquivos Markdown gerados em: {self.config.paths.target}")
        return 1 if error_count else 0

    def _run_docling_for_html_files(self) -> int:
        if not self.config.paths.source.exists():
            self.logger.log(f"Pasta nao encontrada: {self.config.paths.source}")
            return 1

        html_files = sorted(self.config.paths.source.glob("*.html"))
        if not html_files:
            self.logger.log(f"Nenhum HTML encontrado em: {self.config.paths.source}")
            return 0

        self.logger.log(f"Foram encontrados {len(html_files)} HTML(s) em {self.config.paths.source}.")

        try:
            error_count = HtmlDoclingProcessor(
                paths=self.config.paths,
                logger=self.logger,
            ).process(html_files)
        except RuntimeError as exc:
            self.logger.log(str(exc))
            return 1

        self.logger.log(f"Concluido. Arquivos Markdown gerados em: {self.config.paths.target}")
        return 1 if error_count else 0

    def _run_html_to_pdf(self) -> int:
        if not self.config.paths.source.exists():
            self.logger.log(f"Pasta nao encontrada: {self.config.paths.source}")
            return 1

        html_files = sorted(self.config.paths.source.glob("*.html"))
        if not html_files:
            self.logger.log(f"Nenhum HTML encontrado em: {self.config.paths.source}")
            return 0

        self.logger.log(f"Foram encontrados {len(html_files)} HTML(s) em {self.config.paths.source}.")
        self.logger.log("Convertendo HTMLs para PDF...")

        from .html_to_pdf import html_file_to_pdf

        error_count = 0
        for html_file in html_files:
            output_path = self.config.paths.target / f"{html_file.stem}.pdf"
            try:
                html_file_to_pdf(html_file, output_path)
                self.logger.log(f"{html_file.name} -> {output_path.name}")
            except Exception as exc:
                error_count += 1
                self.logger.log(f"{html_file.name}: falha na conversao ({exc})")

        self.logger.log(f"Concluido. Arquivos PDF gerados em: {self.config.paths.target}")
        return 1 if error_count else 0

    def _prepare_markdown_exporter(self) -> MarkdownExporter | None:
        if not self._needs_docling():
            self.logger.log("Modo padrao ativado: apenas dividir PDFs. Para gerar Markdown tambem, use --docling.")
            return None

        mode = self._docling_mode_name()
        self.logger.log(f"Modo Docling ativado com {mode} (device={self.config.docling_device}).")
        try:
            converter = DoclingConverterFactory(
                paths=self.config.paths,
                logger=self.logger,
                device_preference=self.config.docling_device,
                use_ocr=self.config.docling_ocr,
            ).create()
        except Exception as exc:
            self.logger.log(f"Falha ao preparar o Docling: {exc}")
            return None

        return MarkdownExporter(converter=converter, logger=self.logger)

    def _needs_docling(self) -> bool:
        return self.config.docling or self.config.docling_only or self.config.docling_converted

    def _docling_mode_name(self) -> str:
        if self.config.docling_only:
            return "--docling-only"
        if self.config.docling_converted:
            return "--docling-converted"
        return "--docling"


def parse_args() -> AppConfig:
    return CliParser(PROJECT_PATHS).parse()


def main() -> int:
    config = parse_args()
    logger = ConsoleLogger()
    return PdfSplitApplication(config=config, logger=logger).run()
