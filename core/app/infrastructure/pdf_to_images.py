import logging
from pathlib import Path

import pypdfium2 as pdfium
from pypdfium2 import PdfiumError

logger = logging.getLogger(__name__)

class PyPdfiumRenderer:

    def __init__(self, scale: int = 2) -> None:
        self.scale = scale

    def create_output_dir(self, output_dir: Path) -> None:
        output_dir.mkdir(parents=True, exist_ok=True)

    def render_pages(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        source_path = Path(pdf_path)
        target_dir = Path(output_dir)

        if not source_path.is_file():
            raise FileNotFoundError(f"Erreur, le document {source_path} n'existe pas")

        rendered_paths: list[Path] = []

        try:
            with pdfium.PdfDocument(source_path) as pdf:
                if len(pdf) == 0:
                    raise PdfiumError(f"Erreur, le document {source_path} est vide")

                self.create_output_dir(target_dir)

                for index, page in enumerate(pdf):
                    bitmap = None
                    image = None

                    try:
                        bitmap = page.render(scale=self.scale)
                        image = bitmap.to_pil()
                        target = target_dir / f"page_{index + 1:03d}.png"
                        image.save(target, format="PNG")
                        rendered_paths.append(target)
                    finally:
                        if image is not None:
                            image.close()
                            image = None
                        if bitmap is not None:
                            bitmap.close()
                            bitmap = None
                        page.close()
        except Exception:
            logger.exception("Echec du rendu PDF %s", source_path)
            raise

        return rendered_paths
