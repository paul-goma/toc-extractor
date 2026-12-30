from __future__ import annotations

import mimetypes
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types

from app.infrastructure.toc_payload import RawTocExtraction

_DEFAULT_MODEL = "gemini-3.5-flash-lite"
_DEFAULT_PROMPT = (
    "Extrais la table des matières de ces pages de livre au format JSON strict "
    "conforme au schéma demandé (metadata, entries, warnings). "
    "Ne retourne que le JSON"
)


class GeminiTocClientError(RuntimeError):
    """Erreur lors de l'appel à l'API Gemini pour l'extraction de TOC."""


def _detect_mime_type(image_path: Path) -> str:
    mime_type, _ = mimetypes.guess_type(image_path.name)
    if mime_type and mime_type.startswith("image/"):
        return mime_type
    suffix = image_path.suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if suffix == ".webp":
        return "image/webp"
    return "image/png"


class GeminiTocVlmClient:
    """Adaptateur TocVlmClient adossé au SDK google-genai"""

    def __init__(
            self, 
            client: Any | None = None, 
            model: str = _DEFAULT_MODEL, 
            prompt: str = _DEFAULT_PROMPT,
            types_module: Any = types
        ) -> None:
        self._client = client if client is not None else genai.Client()
        self._model = model
        self._prompt = prompt
        self._types = types_module

    def extract_toc_json(self, images: list[Path]) -> str:
        if not images:
            raise ValueError("images must not be empty")

        contents: list[Any] = [self._prompt]
        for image_path in images:
            data = image_path.read_bytes()
            mime_type = _detect_mime_type(image_path=image_path)
            part = self._types.Part.from_bytes(data=data, mime_type=mime_type)
            contents.append(part)

        config = self._types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
            response_schema=RawTocExtraction
        )

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=contents,
                config=config
            )
        except Exception as exc:
            raise GeminiTocClientError("Echec de l'appel Gemini pour la TOC") from exc

        text = getattr(response, "text", None)
        if not text or not text.strip():
            raise GeminiTocClientError("Réponse Gemini vide lors de l'extraction TOC")

        return text