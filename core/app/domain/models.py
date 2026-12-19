from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field

NodeKind = Literal["part", "chapter", "section", "subsection", "appendix", "frontmatter", "backmatter"]

class TocNode(BaseModel):
    id: str
    kind: NodeKind
    label: Optional[str] = None
    title: str = Field(min_length=1)
    page: Optional[str] = None
    children: list[TocNode] = Field(default_factory=lambda: [])


class CoverAsset(BaseModel):
    original_image_path: Optional[str] = None
    enhanced_image_path: Optional[str] = None


class BookMetadata(BaseModel):
    title: str = Field(min_length=1)
    subtitle: Optional[str] = None
    authors: list[str] = Field(default_factory=list)
    publisher: Optional[str] = None
    edition: Optional[str] = None
    language: str = "fr"


class BookModel(BaseModel):
    metadata: BookMetadata
    cover: Optional[CoverAsset] = None
    toc: list["TocNode"] = Field(default_factory=lambda: [])
