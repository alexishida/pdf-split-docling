from __future__ import annotations

from argparse import ArgumentParser, BooleanOptionalAction

from .constants import DEFAULT_DOCLING_DEVICE, DEFAULT_LIMIT_TEXT
from .devices import DoclingDevice
from .models import AppConfig
from .paths import ProjectPaths
from .size_limit import SizeLimitParser


class CliParser:
    def __init__(self, paths: ProjectPaths) -> None:
        self.paths = paths

    def parse(self) -> AppConfig:
        parser = self._build_parser()
        args = parser.parse_args()

        try:
            docling_device = DoclingDevice.validate(args.docling_device)
            limit = SizeLimitParser.parse(args.limit)
        except ValueError as exc:
            parser.error(str(exc))

        return AppConfig(
            docling=args.docling,
            docling_only=args.docling_only,
            docling_converted=args.docling_converted,
            docling_html=args.docling_html,
            html_to_pdf_mode=args.html_to_pdf,
            merge=args.merge,
            merge_converted=args.merge_converted,
            docling_device=docling_device,
            docling_ocr=args.docling_ocr,
            limit=limit,
            paths=self.paths,
        )

    @staticmethod
    def _build_parser() -> ArgumentParser:
        parser = ArgumentParser(
            description=(
                "Divide PDFs da pasta 'originais' em partes de ate 50 MB e, "
                "opcionalmente, gera Markdown com Docling."
            )
        )
        docling_group = parser.add_mutually_exclusive_group()
        docling_group.add_argument(
            "--docling",
            action="store_true",
            help="gera um arquivo .md para cada PDF dividido usando Docling",
        )
        docling_group.add_argument(
            "--docling-only",
            action="store_true",
            help="gera apenas arquivos .md com Docling, sem dividir nem copiar os PDFs",
        )
        docling_group.add_argument(
            "--docling-converted",
            action="store_true",
            help="gera apenas arquivos .md com Docling a partir dos PDFs ja existentes em convertidos",
        )
        docling_group.add_argument(
            "--docling-html",
            action="store_true",
            help="gera arquivos .md com Docling a partir dos HTMLs em originais",
        )
        docling_group.add_argument(
            "--html-to-pdf",
            action="store_true",
            help="converte os HTMLs em originais para PDF em convertidos",
        )
        docling_group.add_argument(
            "--merge-converted",
            action="store_true",
            help="combina os arquivos .md existentes em convertidos em um unico merged.md",
        )
        parser.add_argument(
            "--merge",
            action="store_true",
            help="combina todos os arquivos .md gerados em um unico merged.md e remove os individuais",
        )
        parser.add_argument(
            "--docling-device",
            default=DEFAULT_DOCLING_DEVICE,
            help=(
                "dispositivo do Docling: auto, cpu, cuda, cuda:N, mps ou xpu "
                "(padrao: auto ou valor de PDF_SPLIT_DOCLING_DEVICE)"
            ),
        )
        parser.add_argument(
            "--docling-ocr",
            action=BooleanOptionalAction,
            default=True,
            help="habilita OCR no Docling; use --no-docling-ocr para desativar quando o PDF ja tiver texto",
        )
        parser.add_argument(
            "--limit",
            default=DEFAULT_LIMIT_TEXT,
            help="limite maximo por parte, em MB ou GB, por exemplo: 50MB ou 1.5GB (padrao: 50MB)",
        )
        return parser
