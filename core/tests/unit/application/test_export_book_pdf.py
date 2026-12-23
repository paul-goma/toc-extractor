from pathlib import Path
import pytest

from app.application.export_book_pdf import ExportBookPdfUseCase
from app.domain.models import BookModel, BookMetadata


def test_export_book_pdf_delegates_to_exporter(
    tmp_path: Path,
    sample_book_model: BookModel,
    make_fake_exporter
) -> None:
    output_path = tmp_path / "book_toc.pdf"
    exporter = make_fake_exporter(pdf_path=output_path)
    use_case = ExportBookPdfUseCase(exporter=exporter)

    result = use_case.execute(document=sample_book_model, output_path=output_path)

    assert result == output_path
    assert exporter.calls == [(sample_book_model, output_path)]


def test_export_book_pdf_rejects_blank_title(
    tmp_path: Path,
    make_fake_exporter
) -> None:
    output_path = tmp_path / "book_toc.pdf"
    invalid_model = BookModel(metadata=BookMetadata(title="  ", language="fr"))
    exporter = make_fake_exporter(pdf_path=output_path)
    use_case = ExportBookPdfUseCase(exporter=exporter)

    with pytest.raises(ValueError, match="titre"):
        use_case.execute(document=invalid_model, output_path=output_path)

    assert exporter.calls == []


def test_export_book_pdf_propagates_exporter_error(
    tmp_path: Path,
    sample_book_model: BookModel,
    make_fake_exporter       
) -> None:
    output_path = tmp_path / "book_toc.pdf"
    exporter = make_fake_exporter(
        pdf_path=output_path,
        error=RuntimeError("Echec generation de PDF")
    )
    use_case = ExportBookPdfUseCase(exporter=exporter)

    with pytest.raises(RuntimeError, match="Echec generation de PDF"):
        use_case.execute(document=sample_book_model, output_path=output_path)

    assert exporter.calls == [(sample_book_model, output_path)]