from pathlib import Path
import pypdfium2 as pdfium
from pypdfium2 import PdfiumError

class PyPdfiumRenderer:

    def __init__(self, scale: int = 2) -> None:
        self.scale = scale

    def create_output_dir(self, output_dir: Path) -> None:
        output_dir.mkdir(parents=True, exist_ok=True)

    def render_pages(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        list_image: list[Path] = []

        if not pdf_path.is_file():
            raise FileNotFoundError(f"Erreur, le document {pdf_path} n'existe pas")

        with pdfium.PdfDocument(pdf_path) as pdf:
            if len(pdf) != 0:
                self.create_output_dir(output_dir)
                for index, page in enumerate(pdf):
                    image = None
                    bitmap = None
                    try:
                        bitmap = page.render(scale=self.scale)
                        image = bitmap.to_pil()
                        target = output_dir / f"page_{index + 1:03d}.png"
                        image.save(target, format="PNG")
                        list_image.append(target)
                    finally:
                        if image is not None:
                            image.close()
                        if bitmap is not None:
                            bitmap.close()
                        page.close()
            else:
                raise PdfiumError(f"Erreur, le document {pdf_path} est vide")

        return list_image
