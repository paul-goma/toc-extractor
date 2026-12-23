from pathlib import Path

from app.domain.models import BookModel
from app.domain.ports import PdfRenderer, TocExtractor

class ExtractTocUseCase:
    def __init__(self, renderer: PdfRenderer, extractor: TocExtractor) -> None:
        self.renderer = renderer
        self.extractor = extractor

    def execute(self, pdf_path: Path, output_dir: Path) -> BookModel:        
        images = self.renderer.render_pages(pdf_path=pdf_path, output_dir=output_dir)
        if not images:
            raise ValueError("Aucune image disponible pour l'extraction de la table de contenu")

        return self.extractor.extract(page_images=images)