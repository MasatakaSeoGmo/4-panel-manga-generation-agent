import logging
from pathlib import Path
from typing import List

from google import genai
from google.genai import types
from PIL import Image, ImageDraw, ImageFont

from src.config import Settings
from src.models import Panel, Plot

logger = logging.getLogger(__name__)


class MangaImageClient:
    """Gemini image (Nano Banana Pro) generator with a dry-run placeholder."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = (
            genai.Client(api_key=settings.gemini_api_key)
            if settings.gemini_api_key
            else genai.Client()
        )

    def generate_images(self, plot: Plot, run_id: str, output_dir: Path) -> List[Path]:
        if self.settings.dry_run:
            logger.info("Dry-run enabled; creating placeholder images.")
            return self._create_placeholders(plot.panels, run_id, output_dir)

        if self.settings.gemini_image_layout == "single":
            image_path = self._generate_strip(plot, run_id, output_dir)
            return [image_path]

        image_paths: List[Path] = []
        for idx, panel in enumerate(plot.panels, start=1):
            logger.debug("Requesting image for panel %d: %s", idx, panel.title)
            image_path = output_dir / f"{run_id}_panel_{idx}.png"
            self._call_gemini_image(panel, image_path)
            image_paths.append(image_path)
        return image_paths

    def _call_gemini_image(self, panel: Panel, image_path: Path) -> Path:
        response = self.client.models.generate_content(
            model=self.settings.gemini_image_model,
            contents=[panel.visual or panel.beat],
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(
                    aspect_ratio=self.settings.gemini_image_aspect_ratio,
                    image_size=self.settings.gemini_image_size,
                ),
            ),
        )

        for part in response.parts or []:
            inline = getattr(part, "inline_data", None)
            if inline and inline.data:
                image = part.as_image()
                image.save(image_path)
                return image_path

        raise RuntimeError("Gemini image response contained no inline image data.")

    def _generate_strip(self, plot: Plot, run_id: str, output_dir: Path) -> Path:
        """Generate a single image that contains all 4 panels."""
        prompt = self._build_strip_prompt(plot)
        aspect = (
            self.settings.gemini_image_aspect_ratio_single
            or self.settings.gemini_image_aspect_ratio
        )
        response = self.client.models.generate_content(
            model=self.settings.gemini_image_model,
            contents=[prompt],
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(
                    aspect_ratio=aspect,
                    image_size=self.settings.gemini_image_size,
                ),
            ),
        )
        for part in response.parts or []:
            inline = getattr(part, "inline_data", None)
            if inline and inline.data:
                image = part.as_image()
                image_path = output_dir / f"{run_id}_strip.png"
                image.save(image_path)
                return image_path
        raise RuntimeError("Gemini image response contained no inline image data.")

    @staticmethod
    def _build_strip_prompt(plot: Plot) -> str:
        lines = [
            "Create one single image laid out strictly as a vertical 4-panel manga strip (top to bottom).",
            "Use a tall canvas with four clearly separated panels in one column, with gutters/margins between them.",
            "Leave natural side margins so it looks like a real 4-koma page; avoid edge-to-edge panels.",
            "Do not place panels side-by-side; avoid horizontal or grid layouts.",
            "Ensure readability of each panel in Japanese text space.",
            "Use the following panel descriptions:",
        ]
        for idx, panel in enumerate(plot.panels, start=1):
            lines.append(
                f"Panel {idx}: title={panel.title}; beat={panel.beat}; visual={panel.visual}"
            )
        return "\n".join(lines)

    def _create_placeholders(
        self, panels: List[Panel], run_id: str, output_dir: Path
    ) -> List[Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        image_paths: List[Path] = []
        for idx, panel in enumerate(panels, start=1):
            image = Image.new("RGB", (1024, 1536), color="#fdf6e3")
            draw = ImageDraw.Draw(image)
            title = panel.title or f"Panel {idx}"
            text = f"{title}\n\n{panel.beat}"
            self._draw_centered(draw, text)
            image_path = output_dir / f"{run_id}_panel_{idx}.png"
            image.save(image_path)
            image_paths.append(image_path)
        return image_paths

    @staticmethod
    def _draw_centered(draw: ImageDraw.ImageDraw, text: str) -> None:
        font = ImageFont.load_default()
        lines = text.split("\n")
        max_width = 0
        total_height = 0
        for line in lines:
            size = draw.textbbox((0, 0), line, font=font)
            max_width = max(max_width, size[2] - size[0])
            total_height += (size[3] - size[1]) + 4
        x = (1024 - max_width) / 2
        y = (1536 - total_height) / 2
        for line in lines:
            draw.text((x, y), line, font=font, fill="#002b36")
            y += font.getbbox(line)[3] - font.getbbox(line)[1] + 4
