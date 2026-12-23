from pathlib import Path
import pytest

from app.application.enhance_cover import EnhanceCoverUseCase
from app.domain.models import BookMetadata


def _build_context(tmp_path: Path) -> tuple[Path, Path, BookMetadata]:
    return (
        tmp_path / "raw_cover.png",
        tmp_path / "enhanced_cover.png",
        BookMetadata(title="Analyse numérique des EDP", language="fr")
    )


def test_enhance_cover_delegates_to_enhancer(
    tmp_path: Path,
    make_fake_cover_enhancer
) -> None:
    cover_image, output_path, metadata = _build_context(tmp_path)
    enhancer = make_fake_cover_enhancer(enhanced_cover=output_path)
    use_case = EnhanceCoverUseCase(enhancer=enhancer)

    result = use_case.execute(
        cover_image=cover_image,
        output_path=output_path,
        metadata=metadata
    )

    assert result == output_path
    assert enhancer.calls == [(cover_image, output_path, metadata)]


def test_enhance_cover_propagates_error(
    tmp_path: Path,
    make_fake_cover_enhancer   
) -> None:
    cover_image, output_path, metadata = _build_context(tmp_path)
    enhancer = make_fake_cover_enhancer(
        enhanced_cover=output_path,
        error=RuntimeError("Service de couverture indisponible")
    )
    use_case = EnhanceCoverUseCase(enhancer=enhancer)

    with pytest.raises(RuntimeError, match="Service de couverture indisponible"):
        use_case.execute(
            cover_image=cover_image,
            output_path=output_path,
            metadata=metadata
        )

def test_enhance_cover_rejects_blank_title(
    tmp_path: Path,
    make_fake_cover_enhancer         
) -> None:
    cover_image, output_path, _ = _build_context(tmp_path)
    invalid_metadata = BookMetadata(title="  ", language="fr")
    enhancer = make_fake_cover_enhancer(enhanced_cover=output_path)
    use_case = EnhanceCoverUseCase(enhancer=enhancer)

    with pytest.raises(ValueError, match="titre"):
        use_case.execute(
            cover_image=cover_image,
            output_path=output_path,
            metadata=invalid_metadata
        )

    assert enhancer.calls == []