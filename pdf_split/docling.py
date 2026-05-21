from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from .console import ConsoleLogger
from .devices import DoclingDevice
from .models import TorchRuntimeDetails
from .paths import ProjectPaths


class DoclingConverterFactory:
    def __init__(
        self,
        paths: ProjectPaths,
        logger: ConsoleLogger,
        device_preference: str,
        use_ocr: bool,
    ) -> None:
        self.paths = paths
        self.logger = logger
        self.device_preference = device_preference
        self.use_ocr = use_ocr

    def create(self) -> Any:
        self._configure_environment()
        self.logger.log("Preparando Docling...")

        try:
            from docling.datamodel.base_models import InputFormat
            from docling.datamodel.pipeline_options import PdfPipelineOptions, RapidOcrOptions
            from docling.document_converter import DocumentConverter, PdfFormatOption
            from docling.utils import model_downloader
        except ImportError as exc:
            raise RuntimeError(
                "Docling nao esta disponivel. Verifique se ele foi instalado corretamente em .vendor ou no Python atual."
            ) from exc

        if not self._models_ready():
            self.logger.log("Modelos do Docling nao encontrados. Baixando o conjunto minimo para PDF -> Markdown...")
            model_downloader.download_models(
                output_dir=self.paths.docling_models,
                progress=False,
                with_layout=True,
                with_tableformer=True,
                with_tableformer_v2=False,
                with_code_formula=False,
                with_picture_classifier=False,
                with_rapidocr=self.use_ocr,
                with_easyocr=False,
            )
            self.logger.log("Download dos modelos do Docling concluido.")
        else:
            self.logger.log("Modelos do Docling ja estao prontos.")

        accelerator_options = self._get_accelerator_options()
        self.logger.log(f"Docling configurado para usar {DoclingDevice.describe(self.device_preference)}.")

        pipeline_options = PdfPipelineOptions(
            accelerator_options=accelerator_options,
            artifacts_path=str(self.paths.docling_models),
            do_ocr=self.use_ocr,
            do_table_structure=False,
            force_backend_text=not self.use_ocr,
            images_scale=1.0,
            ocr_batch_size=1,
            layout_batch_size=1,
            table_batch_size=1,
            queue_max_size=4,
            batch_polling_interval_seconds=0.1,
            ocr_options=RapidOcrOptions(
                backend="torch",
                lang=["english"],
                force_full_page_ocr=True,
            ),
        )
        if self.use_ocr:
            self.logger.log(
                "Docling configurado com OCR ativo, pagina inteira via OCR, tabelas desligadas e uso de memoria reduzido."
            )
        else:
            self.logger.log(
                "Docling configurado com OCR desligado, priorizando o texto embutido do PDF e tabelas desligadas."
            )
        return DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )

    def _configure_environment(self) -> None:
        self.paths.hf_cache.mkdir(exist_ok=True)
        self.paths.docling_models.mkdir(exist_ok=True)
        os.environ["HF_HOME"] = str(self.paths.hf_cache)
        os.environ["DOCLING_ARTIFACTS_PATH"] = str(self.paths.docling_models)
        self.logger.log(f"Cache Hugging Face: {self.paths.hf_cache}")
        self.logger.log(f"Modelos Docling: {self.paths.docling_models}")

    def _models_ready(self) -> bool:
        layout_model = self.paths.docling_models / "docling-project--docling-layout-heron" / "model.safetensors"
        table_model = (
            self.paths.docling_models
            / "docling-project--docling-models"
            / "model_artifacts"
            / "tableformer"
            / "accurate"
            / "tableformer_accurate.safetensors"
        )
        rapidocr_det = (
            self.paths.docling_models
            / "RapidOcr"
            / "torch"
            / "PP-OCRv4"
            / "det"
            / "en_PP-OCRv3_det_mobile.pth"
        )
        rapidocr_rec = (
            self.paths.docling_models
            / "RapidOcr"
            / "torch"
            / "PP-OCRv4"
            / "rec"
            / "en_PP-OCRv4_rec_mobile.pth"
        )
        rapidocr_cls = (
            self.paths.docling_models
            / "RapidOcr"
            / "torch"
            / "PP-OCRv4"
            / "cls"
            / "ch_ptocr_mobile_v2.0_cls_mobile.pth"
        )
        rapidocr_keys = (
            self.paths.docling_models
            / "RapidOcr"
            / "paddle"
            / "PP-OCRv4"
            / "rec"
            / "en_PP-OCRv4_rec_mobile"
            / "en_dict.txt"
        )
        rapidocr_font = self.paths.docling_models / "RapidOcr" / "resources" / "fonts" / "FZYTK.TTF"
        required_paths = [layout_model, table_model]
        if self.use_ocr:
            required_paths.extend(
                [
                    rapidocr_det,
                    rapidocr_rec,
                    rapidocr_cls,
                    rapidocr_keys,
                    rapidocr_font,
                ]
            )
        return all(path.exists() for path in required_paths)

    def _get_accelerator_options(self) -> Any:
        try:
            from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
        except ImportError as exc:
            raise RuntimeError("Docling nao esta disponivel para configurar o dispositivo.") from exc

        if self.device_preference == AcceleratorDevice.CUDA.value or self.device_preference.startswith("cuda:"):
            runtime = self._get_torch_runtime_details()
            self.logger.log(f"PyTorch detectado: {runtime.torch_version}")
            self.logger.log(f"CUDA reportado pelo PyTorch: {runtime.cuda_version or 'indisponivel'}")
            if not runtime.cuda_available:
                raise RuntimeError(
                    "CUDA nao esta disponivel neste Python. Instale uma build do PyTorch com suporte CUDA "
                    "compativel com o seu sistema para usar --docling-device cuda."
                )
            self.logger.log(f"GPU detectada: {runtime.device_name}")
            return AcceleratorOptions(device=self.device_preference, num_threads=1)

        if self.device_preference == AcceleratorDevice.AUTO.value:
            try:
                runtime = self._get_torch_runtime_details()
                self.logger.log(f"PyTorch detectado: {runtime.torch_version}")
                self.logger.log(f"CUDA reportado pelo PyTorch: {runtime.cuda_version or 'indisponivel'}")
                if runtime.cuda_available:
                    self.logger.log(f"GPU detectada: {runtime.device_name}")
                else:
                    self.logger.log("CUDA nao disponivel; o Docling escolhera automaticamente um backend compativel.")
            except RuntimeError:
                self.logger.log("PyTorch nao encontrado; o Docling seguira com selecao automatica do backend disponivel.")
            return AcceleratorOptions(device=AcceleratorDevice.AUTO, num_threads=1)

        return AcceleratorOptions(device=self.device_preference, num_threads=1)

    @staticmethod
    def _get_torch_runtime_details() -> TorchRuntimeDetails:
        try:
            import torch
        except ImportError as exc:
            raise RuntimeError("PyTorch nao esta disponivel para configurar o dispositivo do Docling.") from exc

        cuda_available = bool(torch.cuda.is_available())
        return TorchRuntimeDetails(
            torch_version=getattr(torch, "__version__", "desconhecida"),
            cuda_version=getattr(torch.version, "cuda", None),
            cuda_available=cuda_available,
            device_name=torch.cuda.get_device_name(0) if cuda_available else None,
        )


class MarkdownExporter:
    def __init__(self, converter: Any, logger: ConsoleLogger) -> None:
        self.converter = converter
        self.logger = logger

    def export(self, pdf_path: Path, markdown_path: Path | None = None) -> str:
        self.logger.log(f"{pdf_path.name}: iniciando leitura no Docling para gerar Markdown...")
        result = self.converter.convert(str(pdf_path))
        markdown = self._sanitize_markdown(result.document.export_to_markdown())
        markdown_path = markdown_path or pdf_path.with_suffix(".md")
        markdown_path.parent.mkdir(exist_ok=True)
        markdown_path.write_text(markdown, encoding="utf-8")
        self.logger.log(f"{pdf_path.name}: Markdown concluido em {markdown_path.name} ({len(markdown)} caracteres).")
        return f"{pdf_path.name} -> {markdown_path.name} (Markdown Docling)"

    @staticmethod
    def _sanitize_markdown(markdown: str) -> str:
        cleaned = re.sub(r"(?m)^[ \t]*<!-- image -->[ \t]*\r?\n?", "", markdown)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        return cleaned.strip() + "\n" if cleaned.strip() else ""
