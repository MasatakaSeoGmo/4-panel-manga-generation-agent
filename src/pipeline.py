import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Tuple

from src.config import Settings
from src.logger import setup_logging
from src.models import GenerationResult, Plot
from src.services.image_client import MangaImageClient
from src.services.llm_client import PlotLLMClient
from src.ui.viewer import render_html

logger = logging.getLogger(__name__)


class MangaPipeline:
    """Orchestrates plot creation, image generation, storage, and UI export."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.plot_client = PlotLLMClient(settings)
        self.image_client = MangaImageClient(settings)

    def run(self, source_text: str) -> GenerationResult:
        run_id = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        self.settings.ensure_dirs()

        log_path = self.settings.outputs_dir / "logs" / f"{run_id}.log"
        setup_logging(log_path)
        logger.info("Starting generation run_id=%s", run_id)

        plot = self.plot_client.generate_plot(source_text)
        plot_path = self._persist_plot(run_id, plot)
        logger.info("Plot saved to %s", plot_path)

        images_dir = self.settings.outputs_dir / "images"
        image_paths = self.image_client.generate_images(plot, run_id, images_dir)
        logger.info("Generated %d panel images.", len(image_paths))

        html_path = self._persist_view(run_id, image_paths)
        logger.info("Viewer ready at %s", html_path)

        return GenerationResult(
            run_id=run_id,
            plot=plot,
            plot_path=str(plot_path),
            image_paths=[str(p) for p in image_paths],
            log_path=str(log_path),
        )

    def _persist_plot(self, run_id: str, plot: Plot) -> Path:
        path = self.settings.outputs_dir / "plots" / f"{run_id}.json"
        data = {
            "run_id": run_id,
            "source_text": plot.source_text,
            "notes": plot.notes,
            "panels": [
                {"title": p.title, "beat": p.beat, "visual": p.visual}
                for p in plot.panels
            ],
        }
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def _persist_view(self, run_id: str, images: Tuple[Path, ...] | list[Path]) -> Path:
        view_path = self.settings.outputs_dir / f"{run_id}.html"
        return render_html(run_id, list(images), view_path)
