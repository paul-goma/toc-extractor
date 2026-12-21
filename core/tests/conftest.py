from pathlib import Path
import pytest

from app.domain.models import BookMetadata, BookModel

@pytest.fixture
def fixtures_dir() -> Path:
    return Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def pdfs_dir(fixtures_dir: Path) -> Path:
    return fixtures_dir / "pdfs"


@pytest.fixture
def sample_book_model() -> BookModel:
    return BookModel(
        metadata=BookMetadata(
            title="Analyse numérique des EDP",
            language="fr",
        )
    )


class FakePdfRenderer:
    def __init__(self, rendered_pages: list[Path] | None = None) -> None:
        self.rendered_pages = rendered_pages or []
        self.calls: list[tuple[Path, Path]] = []

    def render_pages(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        self.calls.append((pdf_path, output_dir))
        return list(self.rendered_pages)


class FakeTocExtractor: 
    def __init__(self, book_model: BookModel) -> None:
        self.book_model = book_model
        self.calls: list[list[Path]] = []

    def extract(self, page_images: list[Path]) -> BookModel:
        self.calls.append(list(page_images))
        return self.book_model


class FakeCoverEnhancer:
    def __init__(self, enhanced_cover: Path) -> None:
        self.enhanced_cover = enhanced_cover
        self.calls: list[tuple[Path, Path, BookMetadata]] = []

    def enhance(self, cover_image: Path, output_path: Path, metadata: BookMetadata) -> Path:
        self.calls.append((cover_image, output_path, metadata))
        return self.enhanced_cover


class FakeBookPdfExporter:
    def __init__(self, pdf_path: Path) -> None:
        self.pdf_path = pdf_path
        self.calls: list[tuple[BookModel, Path]] = []

    def export(self, document: BookModel, output_path: Path) -> Path:
        self.calls.append((document, output_path))
        return self.pdf_path


@pytest.fixture
def make_fake_renderer():
    def _factory(rendered_pages: list[Path] | None = None) -> FakePdfRenderer:
        return FakePdfRenderer(rendered_pages=rendered_pages)

    return _factory


@pytest.fixture
def make_fake_extractor(sample_book_model: BookModel):
    def _factory(book_model: BookModel | None = None) -> FakeTocExtractor:
        return FakeTocExtractor(book_model=book_model or sample_book_model)

    return _factory


@pytest.fixture
def make_fake_cover_enhancer():
    def _factory(enhanced_cover: Path) -> FakeCoverEnhancer:
        return FakeCoverEnhancer(enhanced_cover=enhanced_cover)

    return _factory


@pytest.fixture
def make_fake_exporter():
    def _factory(pdf_path: Path) -> FakeBookPdfExporter:
        return FakeBookPdfExporter(pdf_path=pdf_path)

    return _factory