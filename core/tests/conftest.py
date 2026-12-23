from collections.abc import Callable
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
    def __init__(self, rendered_pages: list[Path] | None = None, error: Exception | None = None) -> None:
        self.rendered_pages = rendered_pages or []
        self.error = error
        self.calls: list[tuple[Path, Path]] = []

    def render_pages(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        self.calls.append((pdf_path, output_dir))
        if self.error is not None:
            raise self.error
        return list(self.rendered_pages)


class FakeTocExtractor: 
    def __init__(self, book_model: BookModel, error: Exception | None = None) -> None:
        self.book_model = book_model
        self.error = error
        self.calls: list[list[Path]] = []

    def extract(self, page_images: list[Path]) -> BookModel:
        self.calls.append(list(page_images))
        if self.error is not None:
            raise self.error
        return self.book_model


class FakeCoverEnhancer:
    def __init__(self, enhanced_cover: Path, error: Exception | None = None) -> None:
        self.enhanced_cover = enhanced_cover
        self.error = error
        self.calls: list[tuple[Path, Path, BookMetadata]] = []

    def enhance(self, cover_image: Path, output_path: Path, metadata: BookMetadata) -> Path:
        self.calls.append((cover_image, output_path, metadata))
        if self.error is not None:
            raise self.error
        return self.enhanced_cover


class FakeBookPdfExporter:
    def __init__(self, pdf_path: Path, error: Exception | None = None) -> None:
        self.pdf_path = pdf_path
        self.error = error
        self.calls: list[tuple[BookModel, Path]] = []

    def export(self, document: BookModel, output_path: Path) -> Path:
        self.calls.append((document, output_path))
        if self.error is not None:
            raise self.error
        return self.pdf_path


@pytest.fixture
def make_fake_renderer() -> Callable[..., FakePdfRenderer]:
    def _factory(rendered_pages: list[Path] | None = None, error: Exception | None = None) -> FakePdfRenderer:
        return FakePdfRenderer(rendered_pages=rendered_pages, error=error)

    return _factory


@pytest.fixture
def make_fake_extractor(sample_book_model: BookModel) -> Callable[..., FakeTocExtractor]:
    def _factory(book_model: BookModel | None = None, error: Exception | None = None) -> FakeTocExtractor:
        model = book_model if book_model is not None else sample_book_model.model_copy(deep=True)
        return FakeTocExtractor(book_model=model or sample_book_model, error=error)

    return _factory


@pytest.fixture
def make_fake_cover_enhancer() -> Callable[..., FakeCoverEnhancer]:
    def _factory(enhanced_cover: Path, error: Exception | None = None) -> FakeCoverEnhancer:
        return FakeCoverEnhancer(enhanced_cover=enhanced_cover, error=error)

    return _factory


@pytest.fixture
def make_fake_exporter() -> Callable[..., FakeBookPdfExporter]:
    def _factory(pdf_path: Path, error: Exception | None = None) -> FakeBookPdfExporter:
        return FakeBookPdfExporter(pdf_path=pdf_path, error=error)

    return _factory