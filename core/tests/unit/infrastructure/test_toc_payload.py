import pytest 
from pydantic import ValidationError

from app.domain.models import BookMetadata, BookModel
from app.infrastructure.toc_payload import RawTocEntry, RawTocExtraction, to_book_model


def test_to_book_model_reconstructs_nested_hierarchy_and_trims_fields() -> None:
    payload = RawTocExtraction(
        metadata=BookMetadata(title="Analyse numérique des EDP", language="fr"),
        entries=[
            RawTocEntry(
                id="front",
                parent_id=None,
                kind="frontmatter",
                label="Préface",
                title="  Avant-propos  ",
                page=" iv ",
            ),
            RawTocEntry(
                id="p1",
                parent_id=None,
                kind="part",
                label="Partie I",
                title="Equations elliptiques",
                page="1",
            ),
            RawTocEntry(
                id="c1",
                parent_id="p1",
                kind="chapter",
                label="Chapitre 1",
                title="Formulation variationnelle",
                page="3",
            ),
            RawTocEntry(
                id="s1",
                parent_id="c1",
                kind="section",
                label="1.1",
                title="Espace de Sobolev",
                page="12",
            ),
        ]
    )

    model = to_book_model(payload)

    assert isinstance(model, BookModel)
    assert [node.id for node in model.toc] == ["front", "p1"]
    assert model.toc[0].page == "iv"    
    assert model.toc[0].title == "Avant-propos"
    assert model.toc[1].children[0].id == "c1"
    assert model.toc[1].children[0].children[0].id == "s1"


def test_to_book_model_promotes_orphan_and_self_parent_to_root() -> None:
    payload = RawTocExtraction(
        metadata=BookMetadata(title="LIvre test", language="fr"),
        entries=[
            RawTocEntry(
                id="cycle",
                parent_id="cycle",
                kind="chapter",
                title="Chapitre cyclique",
                page="5",
            ),
            RawTocEntry(
                id="orphan",
                parent_id="missing_parent",
                kind="section",
                title="Section orpheline",
                page="9",
            )
        ]
    )

    model = to_book_model(payload)

    assert [node.id for node in model.toc] == ["cycle", "orphan"]


def test_to_book_model_preserves_duplicate_ids_without_losing_nodes() -> None:
    payload = RawTocExtraction(
        metadata=BookMetadata(title="Livre test", language="fr"),
        entries=[
            RawTocEntry(id="dup", parent_id=None, kind="chapter", title="Premier", page="10"),
            RawTocEntry(id="dup", parent_id=None, kind="chapter", title="Second", page="20")
        ]
    )

    model = to_book_model(payload)

    assert [node.title for node in model.toc] == ["Premier", "Second"]


def test_raw_toc_entry_rejects_blank_title() -> None:
    with pytest.raises(ValidationError):
        RawTocEntry(id="1", parent_id=None, kind="chapter", title="     ", page="1")