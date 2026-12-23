from pathlib import Path

from app.domain.models import BookModel
from app.domain.ports import BookPdfExporter

class ExportBookPdfUseCase:
    def __init__(self, exporter: BookPdfExporter) -> None:
        self.exporter = exporter

    def execute(self, document: BookModel, output_path: Path) -> Path:
        title = document.metadata.title
        if not title or not title.strip():
            raise ValueError("Le titre du document est requis pour l'export PDF")

        return self.exporter.export(document=document, output_path=output_path)