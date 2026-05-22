from __future__ import annotations

from pathlib import Path
from typing import Final

_SUPPORTED_BACKENDS: Final[tuple[str, ...]] = ("weasyprint", "xhtml2pdf")


def html_to_pdf(
    html: str,
    output_path: str | Path,
    *,
    base_url: str | Path | None = None,
) -> Path:
    """Converte uma string HTML em PDF usando um backend disponivel.

    A funcao tenta, nesta ordem:
    1. weasyprint
    2. xhtml2pdf

    Args:
        html: Conteudo HTML completo ou parcial.
        output_path: Caminho do PDF de saida.
        base_url: Base para resolver assets relativos, como CSS e imagens.

    Returns:
        O caminho absoluto do PDF gerado.

    Raises:
        RuntimeError: Quando nenhum backend suportado esta instalado ou a
            conversao falha.
        ValueError: Quando o HTML informado estiver vazio.
    """

    if not html or not html.strip():
        raise ValueError("O HTML informado esta vazio.")

    destination = Path(output_path).expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)

    base_url_text = _normalize_base_url(base_url, destination.parent)

    for backend in _SUPPORTED_BACKENDS:
        renderer = _BACKEND_RENDERERS[backend]
        try:
            renderer(html, destination, base_url_text)
            return destination
        except ModuleNotFoundError:
            continue
        except Exception as exc:  # pragma: no cover - depende do backend instalado
            raise RuntimeError(f"Falha ao converter HTML para PDF com {backend}: {exc}") from exc

    supported = ", ".join(_SUPPORTED_BACKENDS)
    raise RuntimeError(
        "Nenhum backend de conversao HTML -> PDF esta instalado. "
        f"Instale um dos seguintes pacotes: {supported}."
    )


def html_file_to_pdf(
    html_path: str | Path,
    output_path: str | Path | None = None,
) -> Path:
    """Converte um arquivo HTML em PDF."""

    source = Path(html_path).expanduser().resolve()
    html = source.read_text(encoding="utf-8")
    destination = output_path or source.with_suffix(".pdf")
    return html_to_pdf(html, destination, base_url=source.parent)


def _normalize_base_url(base_url: str | Path | None, fallback_dir: Path) -> str:
    if base_url is None:
        return fallback_dir.as_uri()

    if isinstance(base_url, Path):
        return base_url.expanduser().resolve().as_uri()

    possible_path = Path(base_url).expanduser()
    if possible_path.exists():
        return possible_path.resolve().as_uri()

    return base_url


def _render_with_weasyprint(html: str, output_path: Path, base_url: str) -> None:
    from weasyprint import HTML

    HTML(string=html, base_url=base_url).write_pdf(str(output_path))


def _render_with_xhtml2pdf(html: str, output_path: Path, base_url: str) -> None:
    from xhtml2pdf import pisa

    with output_path.open("wb") as target:
        status = pisa.CreatePDF(html, dest=target, path=base_url)

    if status.err:
        raise RuntimeError("xhtml2pdf retornou erro durante a renderizacao.")


_BACKEND_RENDERERS = {
    "weasyprint": _render_with_weasyprint,
    "xhtml2pdf": _render_with_xhtml2pdf,
}
