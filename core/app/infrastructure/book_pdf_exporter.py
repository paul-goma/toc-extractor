from __future__ import annotations

from pathlib import Path
from typing import Protocol

from app.domain.models import BookModel, TocNode

_PDF_HEADER = b"%PDF-1.4\n"
_PAGE_MEDIA_BOX = b"[0 0 595 842]"
_MAX_LINES_PER_PAGE = 45


class BookPdfExportError(RuntimeError):
    """Erreur technique lors de l'export PDF d'un BookModel."""


class PdfDocumentWriter(Protocol):
    """Port interne d'écriture PDF pour isoler le moteur de rendu."""

    def render(self, lines: list[str]) -> bytes: ...


def _escape_pdf_text(text: str) -> str:
    ascii_text = text.encode("ascii", errors="replace").decode("ascii")
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _flatten_toc(nodes: list[TocNode], depth: int = 0) -> list[str]:
    lines: list[str] = []
    prefix = f"{'   ' * depth}- "
    for node in nodes:
        label = f"{node.label} " if node.label else ""
        page = f" (p. {node.page})" if node.page else ""
        lines.append(f"{prefix}[{node.kind}] {label}{node.title}{page}")
        if node.children:
            lines.extend(_flatten_toc(node.children, depth + 1))
    return lines


def _build_lines(book: BookModel) -> list[str]:
    lines = [f"Titre : {book.metadata.title}"]
    if book.metadata.language:
        lines.append(f"Langue : {book.metadata.language}")
    lines.append("")
    lines.extend(_flatten_toc(book.toc))
    return lines


def _build_content_stream(lines: list[str]) -> bytes:
    commands = ["BT", "/F1 11 Tf", "50 760 Td", "14 TL"]
    for index, line in enumerate(lines[:_MAX_LINES_PER_PAGE]):
        escaped = _escape_pdf_text(line)
        op = "Tj" if index == 0 else "T* Tj"
        if index == 0:
            commands.append(f"({escaped}) Tj")
        else:
            commands.append(f"T* ({escaped}) Tj")
    commands.append("ET")
    return "\n".join(commands).encode("ascii")


def _assemble_pdf(objects: list[bytes]) -> bytes:
    buffer = bytearray(_PDF_HEADER)
    offsets: list[int] = [0]

    for obj in objects:
        offsets.append(len(buffer))
        buffer.extend(obj)

    xref_pos = len(buffer)
    buffer.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    buffer.extend(b"0000000000 65535 f  \n")
    for offset in  offsets[1:]:
        buffer.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

    buffer.extend(
        f"trailer << /Size {len(offsets)} /Root 1 0 R >> \n"
        f"startxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(buffer)


class MinimalPdfWriter:
    """Writer PDF 1.4 léger sans dépendances externe."""

    def render(self, lines: list[str]) -> bytes:
        stream = _build_content_stream(lines=lines)

        objects = [
            b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
            b"2 0 obj << Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
            (
                f"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox ".encode("ascii") 
                + _PAGE_MEDIA_BOX +
                b" /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj\n"
            ),
            b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
            (
                f"5 0 obj << /Length {len(stream)} >>\nstream\n".encode("ascii")
                + stream + 
                b"\nendstream\nendobj\n"
            ),
        ]

        return _assemble_pdf(objects=objects)



class BookPdfExporter:
    """Adaptateur Infrastructure d'export PDF d'un BookModel."""

    def __init__(self, writer: PdfDocumentWriter | None = None) -> None:
        self._writer: PdfDocumentWriter = writer or MinimalPdfWriter()

    def export(self, book: BookModel, output_path: Path) -> Path:
        if output_path.exists() and output_path.is_dir():
            raise BookPdfExportError(f"Output path is a directory: {output_path}")

        lines = _build_lines(book)
        pdf_bytes = self._writer.render(lines)

        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(pdf_bytes)
        except OSError as exc:
            raise BookPdfExportError(f"Failed to write PDF to {output_path}") from exc

        return output_path