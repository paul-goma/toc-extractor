from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Protocol

from pydantic import ValidationError

from app.domain.models import BookModel
from app.infrastructure.toc_payload import RawTocExtraction, to_book_model

logger = logging.getLogger(__name__)

_FENCE_PATTERN = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


class TocExtractionError(RuntimeError):
    """Erreur technique lors de l'extraction ou du mapping de la TOC."""


class TocVlmClient(Protocol):
    """Port d'infrastructure interne pour isoler un SDK ou un moteur VLM."""

    def extract_toc_json(self, images: list[Path]) -> str: ...


def _natural_sort_key(path: Path) -> list[object]:
    parts = re.split(r"(\d+)", path.name.lower())
    return [int(part) if part.isdigit() else part for part in parts]


def _prepare_images(page_images: list[Path]) -> list[Path]:
    if not page_images:
        raise ValueError("page_images must not be empty")

    for image_path in page_images:
        if not image_path.is_file():
            raise FileNotFoundError(f"Image file not found: {image_path}")

    return sorted(page_images, key=_natural_sort_key)


def _strip_markdown_fences(raw_response: str) -> str:
    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        cleaned = _FENCE_PATTERN.sub("", cleaned).strip()
    return cleaned


def _parse_payload(raw_response: str) -> RawTocExtraction:
    cleaned = _strip_markdown_fences(raw_response=raw_response)
    try:
        raw_data = json.loads(cleaned)
        return RawTocExtraction.model_validate(raw_data)
    except (json.JSONDecodeError, TypeError, ValidationError) as exc:
        raise TocExtractionError("Invalid VLM TOC payload") from exc
    

class VlmTocExtractor:
    """Adaptateur Infrastructure du port TocExtractor basé sur un client VLM."""

    def __init__(self, client: TocVlmClient) -> None:
        self._client = client

    def extract(self, page_images: list[Path]) -> BookModel:
        ordered_images = _prepare_images(page_images=page_images)

        try:
            raw_response = self._client.extract_toc_json(ordered_images)
        except Exception as exc:
            raise TocExtractionError("VLM client failed during TOC extraction") from exc

        payload = _parse_payload(raw_response=raw_response)

        if payload.warnings:
            logger.warning("TOC extraction warnings (%d): %s", len(payload.warnings), payload.warnings)

        return to_book_model(payload)