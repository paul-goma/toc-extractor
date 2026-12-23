from pathlib import Path

from app.domain.models import BookMetadata
from app.domain.ports import CoverEnhancer


class EnhanceCoverUseCase:
    def __init__(self, enhancer: CoverEnhancer) -> None:
        self.enhancer = enhancer

    def execute(self, cover_image: Path, output_path: Path, metadata: BookMetadata) -> Path:
        if not metadata.title or not metadata.title.strip():
            raise ValueError("Le titre des métadonnées est requis pour améliorer la couverture")
        
        return self.enhancer.enhance(cover_image=cover_image, output_path=output_path, metadata=metadata)