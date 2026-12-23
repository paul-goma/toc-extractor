from pathlib import Path
import pytest

from app.application.extract_toc import ExtractTocUseCase
from app.domain.models import BookModel


def test_execute_renders_then_extracts_book_model(
    tmp_path: Path,
    make_fake_renderer,
    make_fake_extractor,
    sample_book_model: BookModel
) -> None:
    pdf_path = tmp_path / "sample.pdf"
    output_dir = tmp_path / "pages"
    expected_pages = [output_dir / "page_001.png", output_dir / "page_002.png"]

    renderer = make_fake_renderer(rendered_pages=expected_pages)
    extractor = make_fake_extractor(book_model=sample_book_model)
    use_case = ExtractTocUseCase(renderer=renderer, extractor=extractor)

    result = use_case.execute(pdf_path=pdf_path, output_dir=output_dir)

    assert result == sample_book_model
    assert renderer.calls == [(pdf_path, output_dir)]
    assert extractor.calls == [expected_pages]


def test_execute_stops_if_renderer_fails(
    tmp_path: Path,
    make_fake_renderer,
    make_fake_extractor       
) -> None:
    pdf_path = tmp_path / "missing.pdf"
    output_dir = tmp_path / "pages"

    renderer = make_fake_renderer(error=FileNotFoundError("PDF introuvable"))
    extractor = make_fake_extractor()
    use_case = ExtractTocUseCase(renderer=renderer, extractor=extractor)

    with pytest.raises(FileNotFoundError):
        use_case.execute(pdf_path=pdf_path, output_dir=output_dir)

    assert extractor.calls == []


def test_execute_raises_when_no_pages_rendered(
    tmp_path: Path,
    make_fake_renderer,
    make_fake_extractor    
) -> None:
    pdf_path = tmp_path / "empty.pdf"
    output_dir = tmp_path / "pages"

    renderer = make_fake_renderer(rendered_pages=[])
    extractor = make_fake_extractor()
    use_case = ExtractTocUseCase(renderer=renderer, extractor=extractor)

    with pytest.raises(ValueError):
        use_case.execute(pdf_path=pdf_path, output_dir=output_dir)

    assert extractor.calls == []


def test_execute_propagates_extractor_error(
    tmp_path: Path,
    make_fake_renderer,
    make_fake_extractor
) -> None:
    pdf_path = tmp_path / "sample.pdf"
    output_dir = tmp_path / "pages"
    expected_pages = [output_dir / "page_001.png"]

    renderer = make_fake_renderer(rendered_pages=expected_pages)
    extractor = make_fake_extractor(error=RuntimeError("VLM indisponible"))
    use_case = ExtractTocUseCase(renderer=renderer, extractor=extractor)

    with pytest.raises(RuntimeError, match="VLM indisponible"):
        use_case.execute(pdf_path=pdf_path, output_dir=output_dir)

    assert extractor.calls == [expected_pages]