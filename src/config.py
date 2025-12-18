import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass
class Settings:
    """Runtime configuration."""

    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-pro")
    gemini_language: str = os.getenv("GEMINI_LANGUAGE", "ja")
    gemini_image_model: str = os.getenv(
        "GEMINI_IMAGE_MODEL", "gemini-3-pro-image-preview"
    )
    gemini_image_aspect_ratio: str = os.getenv("GEMINI_IMAGE_ASPECT_RATIO", "16:9")
    gemini_image_size: str = os.getenv("GEMINI_IMAGE_SIZE", "2K")
    gemini_image_layout: str = os.getenv("GEMINI_IMAGE_LAYOUT", "multi")  # multi|single
    gemini_image_aspect_ratio_single: str = os.getenv(
        "GEMINI_IMAGE_ASPECT_RATIO_SINGLE", "9:16"
    )  # API-allowed tall ratio
    outputs_dir: Path = Path(os.getenv("OUTPUTS_DIR", "outputs"))
    dry_run: bool = _as_bool(os.getenv("DRY_RUN"), default=False)
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT_SEC", "60"))

    def ensure_dirs(self) -> None:
        (self.outputs_dir / "plots").mkdir(parents=True, exist_ok=True)
        (self.outputs_dir / "images").mkdir(parents=True, exist_ok=True)
        (self.outputs_dir / "logs").mkdir(parents=True, exist_ok=True)
