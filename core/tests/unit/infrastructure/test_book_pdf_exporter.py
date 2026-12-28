from pathlib import Path
import pytest

from app.domain.models import BookMetadata, BookModel, TocNode
from app.infrastructure.book_pdf_exporter import BookPdfExportError, BookPdfExporter


class RecordingWriter:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def render(self, lines: list[str]) -> bytes:
        self.lines = list(lines)
        return b"%PDF-1.4\n%%EOF\n"
    

def _sample_book(*, with_toc: bool = True) -> BookModel:
    toc = (
        [
            TocNode(
                id="p1",
                kind="part",
                label="Partie I",
                title="Fondements",
                page="1",
                children=[
                    TocNode(
                        id="c1",
                        kind="chapter",
                        label="Chapitre 1",
                        title="Introduction",
                        page="3",
                        children=[
                            TocNode(
                                id="s1",
                                kind="section",
                                label="1.1",
                                title="Définitions",
                                page="5"
                            )
                        ]
                    )
                ]
            )
        ] if with_toc else []
    )

    return BookModel(metadata=BookMetadata(title="Analyse numérique", language="fr"), toc=toc)


def test_export_creates_parent_dirs_and_writes_pdf_header(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "out" / "toc.pdf"
    exporter = BookPdfExporter()
    result = exporter.export(_sample_book(), output)

    assert result == output
    assert output.is_file()

    content = output.read_bytes()
    assert len(content) > 0
    assert content.startswith(b"%PDF-")


def test_export_handles_empty_toc(tmp_path: Path) -> None:
    output = tmp_path / "empty_toc.pdf"
    exporter = BookPdfExporter()
    exporter.export(_sample_book(with_toc=False), output)

    assert output.is_file()
    assert output.read_bytes().startswith(b"%PDF-")


def test_export_rejects_directory_as_output_path(tmp_path: Path) -> None:
    exporter = BookPdfExporter()

    with pytest.raises(BookPdfExportError):
       exporter.export(_sample_book(), tmp_path) 


def test_export_passes_metadata_and_flattened_toc_to_writer(tmp_path: Path) -> None:
    writer = RecordingWriter()
    exporter = BookPdfExporter(writer=writer)
    output = tmp_path / "recorded.pdf"

    exporter.export(_sample_book(), output)

    assert writer.lines == [
        "Titre : Analyse numérique",
        "Langue : fr",
        "",
        "- [part] Partie I Fondements (p. 1)",
        "   - [chapter] Chapitre 1 Introduction (p. 3)",
        "      - [section] 1.1 Définitions (p. 5)"
    ]


def test_export_raises_error_when_write_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = tmp_path / "out" / "toc.pdf"
    exporter = BookPdfExporter()

    def _fail_write(_self: Path, _data: bytes) -> int:
        raise OSError("disk full")

    monkeypatch.setattr(Path, "write_bytes", _fail_write)

    with pytest.raises(BookPdfExportError, match="Failed to write PDF"):
        exporter.export(_sample_book(), output)