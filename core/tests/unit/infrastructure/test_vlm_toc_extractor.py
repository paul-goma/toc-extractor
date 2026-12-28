from pathlib import Path
import json
import pytest

from app.domain.models import BookModel
from app.infrastructure.vlm_toc_extractor import TocExtractionError, VlmTocExtractor


class StubVlmCLient:
    def __init__(self, response: str | Exception) -> None:
        self._response = response
        self.seen_images: list[Path] = []

    def extract_toc_json(self, images: list[Path]) -> str:
        self.seen_images = list(images)
        if isinstance(self._response, Exception):
            raise self._response
        return self._response


def test_extract_rejects_empty_image_list() -> None:
    extractor = VlmTocExtractor(client=StubVlmCLient("{}"))

    with pytest.raises(ValueError):
        extractor.extract([])


def test_extract_rejects_missing_image_file(tmp_path: Path) -> None:
    missing = tmp_path / "page_001.png"
    extractor = VlmTocExtractor(client=StubVlmCLient("{}"))

    with pytest.raises(FileNotFoundError):
        extractor.extract([missing])


def test_extract_sorts_images_naturally_before_calling_client(tmp_path: Path) -> None:
    p10 = tmp_path / "page_10.png"
    p2 = tmp_path / "page_2.png"
    p1 = tmp_path / "page_1.png"
    for p in (p10, p2, p1):
        p.write_bytes(b"fake-png")

    payload = {"metadata": {"title": "Livre test", "language": "fr"}, "entries": [], "warnings": []}
    client = StubVlmCLient(json.dumps(payload))
    extractor = VlmTocExtractor(client=client)

    model = extractor.extract([p10, p2, p1])

    assert isinstance(model, BookModel)
    assert client.seen_images == [p1, p2, p10]


def test_extract_maps_valid_json_to_book_model(tmp_path: Path) -> None:
    img = tmp_path / "page_001.png"
    img.write_bytes(b"fake-png")

    payload = {
        "metadata": {"title": "Analyse numérique", "language": "fr"},
        "entries": [
            {
                "id": "c1",
                "parent_id": None,
                "kind": "chapter",
                "label": "Chapitre 1",
                "title": "Introduction",
                "page": "1"
            }
        ],
        "warnings": ["Page 2 unverified"]
    }
    extractor = VlmTocExtractor(client=StubVlmCLient(json.dumps(payload)))
    model = extractor.extract([img])

    assert model.metadata.title == "Analyse numérique"
    assert [node.id for node in model.toc] == ["c1"]


def test_extract_wraps_invalid_json_in_domain_infra_error(tmp_path: Path) -> None:
    img = tmp_path / "page_001.png"
    img.write_bytes(b"fake-png")
    extractor = VlmTocExtractor(client=StubVlmCLient("{not valid json"))

    with pytest.raises(TocExtractionError):
        extractor.extract([img])


def test_extract_wraps_schema_missmatch_in_infra_error(tmp_path: Path) -> None:
    img = tmp_path / "page_001.png"
    img.write_bytes(b"fake-png")
    bad_payload = json.dumps({"metadata": {"title": "Test"}, "entries": [{"id": "1"}]})
    extractor = VlmTocExtractor(client=StubVlmCLient(bad_payload))

    with pytest.raises(TocExtractionError):
        extractor.extract([img])


def test_extract_wraps_client_faulure_in_infra_error(tmp_path: Path) -> None:
    img = tmp_path / "page_001.png"
    img.write_bytes(b"fake-png")
    extractor = VlmTocExtractor(client=StubVlmCLient(RuntimeError("API timeout")))

    with pytest.raises(TocExtractionError):
        extractor.extract([img])


def test_extract_accepts_markdown_fenced_json(tmp_path: Path) -> None:
    img = tmp_path / "page_001.png"
    img.write_bytes(b"fake-png")

    payload = {
        "metadata": {"title": "Analyse numérique", "language": "fr"},
        "entries": [
            {
                "id": "c1",
                "parent_id": None,
                "kind": "chapter",
                "label": "Chapitre 1",
                "title": "Introduction",
                "page": "1"
            }
        ],
        "warnings": []
    }
    fenced_response = f"```json\n{json.dumps(payload, ensure_ascii=False)}\n```"
    extractor = VlmTocExtractor(client=StubVlmCLient(fenced_response))
    model = extractor.extract([img])

    assert model.metadata.title == "Analyse numérique"
    assert [node.id for node in model.toc] == ["c1"]
