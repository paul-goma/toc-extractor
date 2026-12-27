from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.models import BookMetadata, BookModel, NodeKind, TocNode

class RawTocEntry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: str = Field(min_length=1)
    parent_id: Optional[str]
    kind: NodeKind
    label: Optional[str] = None
    title: str = Field(min_length=1)
    page: Optional[str] = None

    @field_validator("title")
    @classmethod
    def validate_title_not_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("Le titre ne doit pas être vide")
        return value


class RawTocExtraction(BaseModel):
    metadata: BookMetadata
    entries: list[RawTocEntry] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


def to_book_model(payload: RawTocExtraction) -> BookModel:
    entries_with_nodes: list[tuple[RawTocEntry, TocNode]] = []
    parents_by_id: dict[str, TocNode] = {}

    for entry in payload.entries:
        node = TocNode(
            id=entry.id,
            kind=entry.kind,
            label=entry.label or None,
            title=entry.title,
            page=entry.page or None
        )
        entries_with_nodes.append((entry, node))
        parents_by_id.setdefault(entry.id, node)

    roots: list[TocNode] = []
    for entry, node in entries_with_nodes:
        parent = (parents_by_id.get(entry.parent_id) if entry.parent_id and entry.parent_id != entry.id else None)
        if parent is not None:
            parent.children.append(node)
        else:
            roots.append(node)

    return BookModel(metadata=payload.metadata, toc=roots)