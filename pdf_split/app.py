from __future__ import annotations

from .cli import CliParser
from .console import ConsoleLogger
from .constants import PROJECT_PATHS
from .docling import DoclingConverterFactory, MarkdownExporter
from .docling_only import DoclingOnlyProcessor
from .models import AppConfig
from .splitter import PdfFileFinder, PdfSplitter


class PdfSplitApplication:
    def __init__(self, config: AppConfig, logger: ConsoleLogger) -> None:
        self.config = config
        self.logger = logger

    def run(self) -> int:
        self.config.paths.target.mkdir(exist_ok=True)

        if self.config.docling_converted:
            return self._run_docling_for_converted_files()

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
