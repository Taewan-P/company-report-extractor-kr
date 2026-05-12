from __future__ import annotations

from pathlib import Path
import shutil

from .errors import ConversionError


def convert_pdf_to_markdown(pdf_path: Path, markdown_path: Path) -> None:
    try:
        import opendataloader_pdf  # type: ignore[import-not-found]
    except Exception as exc:  # pragma: no cover - exercised when dependency is absent
        raise ConversionError("opendataloader-pdf is required for PDF-to-Markdown conversion.") from exc

    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if hasattr(opendataloader_pdf, "convert"):
            opendataloader_pdf.convert(input_path=str(pdf_path), output_dir=str(markdown_path.parent), format="markdown")
            generated = markdown_path.parent / f"{pdf_path.stem}.md"
            if generated.exists() and generated != markdown_path:
                shutil.move(str(generated), markdown_path)
        elif hasattr(opendataloader_pdf, "convert_pdf"):
            opendataloader_pdf.convert_pdf(str(pdf_path), str(markdown_path), output_format="markdown")
        else:
            raise AttributeError("No supported convert function found in opendataloader_pdf.")
        if not markdown_path.exists():
            raise FileNotFoundError(f"expected Markdown output was not created: {markdown_path}")
    except Exception as exc:
        raise ConversionError(f"PDF conversion failed for {pdf_path}: {exc}") from exc
