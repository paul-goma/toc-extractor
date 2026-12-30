from pathlib import Path
import pytest

from app.infrastructure.gemini_toc_vlm_client import GeminiTocVlmClient
from app.infrastructure.toc_payload import RawTocExtraction


class FakePart:
    def __init__(self, data: bytes, mime_type: str) -> None:
        self.data = data
        self.mime_type = mime_type


class FakeConfig:
    def __init__(self, **kwargs) -> None:
        self.kwargs = kwargs


class FakeTypes:
    class Part:
        @staticmethod
        def from_bytes(*, data: bytes, mime_type: str) -> FakePart:
            return FakePart(data=data, mime_type=mime_type)

    GenerateContentConfig = FakeConfig


class FakeResponse:
    def __init__(self, text: str | None) -> None:
        self.text = text


class FakeModelsApi:
    def __init__(self, response: FakeResponse | Exception) -> None:
        self._response = response
        self.calls: list[dict] = []

    def generate_content(self, **kwargs) -> FakeResponse:
        self.calls.append(kwargs)
        if isinstance(self._response, Exception):
            raise self._response
        return self._response


class FakeGenAiClient:
    def __init__(self, response: FakeResponse | Exception) -> None:
        self.models = FakeModelsApi(response=response)


def test_extract_toc_json_sends_prompt_and_image_parts(tmp_path: Path) -> None:
    img = tmp_path / "page_001.png"
    img.write_bytes(b"\x89PNG\r\n")
    sdk_client = FakeGenAiClient(FakeResponse('{"metadata":{"title":"Test"},"entries":[]}'))

    adapter = GeminiTocVlmClient(
        client=sdk_client,
        model="gemini-3.5-flash-lite",
        types_module=FakeTypes,
    )
    raw = adapter.extract_toc_json([img])

    assert raw.startswith("{")
    assert len(sdk_client.models.calls) == 1

    call = sdk_client.models.calls[0]
    assert call["model"] == "gemini-3.5-flash-lite"
    assert len(call["contents"]) == 2
    assert isinstance(call["contents"][1], FakePart)
    assert call["contents"][1].mime_type == "image/png"

    config = call["config"]
    assert config.kwargs["response_mime_type"] == "application/json"
    assert config.kwargs["response_schema"] is RawTocExtraction
    assert config.kwargs["temperature"] == 0


def test_extract_toc_json_rejects_empty_response(tmp_path: Path) -> None:
    img = tmp_path / "page_001.png"
    img.write_bytes(b"\x89PNG\r\n")
    sdk_client = FakeGenAiClient(FakeResponse(None))

    adapter = GeminiTocVlmClient(
        client=sdk_client,
        model="gemini-3.5-flash-lite",
        types_module=FakeTypes,
    )

    with pytest.raises(RuntimeError, match="vide"):
        adapter.extract_toc_json([img])    
