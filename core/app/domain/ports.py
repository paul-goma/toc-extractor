from pathlib import Path
from typing import Protocol

from app.domain.models import BookMetadata, BookModel


class PdfRenderer(Protocol):
    def render_pages(self, pdf_path: Path, output_dir: Path) -> list[Path]: ...


class TocExtractor(Protocol):
    def extract(self, page_images: list[Path]) -> BookModel: ...


class CoverEnhancer(Protocol):
    def enhance(self, cover_image: Path, output_path: Path, metadata: BookMetadata) -> Path: ...


class BookPdfExporter(Protocol):
    def export(self, document: BookModel, output_path: Path) -> Path: ...