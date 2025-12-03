import json
import logging
from typing import Any, Dict, List

from google import genai

from src.config import Settings
from src.models import Panel, Plot
from src.prompts import PLOT_PROMPT

logger = logging.getLogger(__name__)


class PlotLLMClient:
    """Gemini-backed plot generator with a dry-run fallback."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = (
            genai.Client(api_key=settings.gemini_api_key)
            if settings.gemini_api_key
            else genai.Client()
        )

    def generate_plot(self, source_text: str) -> Plot:
        if self.settings.dry_run:
            logger.info("Dry-run enabled; returning a sample plot.")
            return self._sample_plot(source_text)

        prompt = PLOT_PROMPT.format(source_text=source_text)
        logger.debug("Sending prompt to Gemini model=%s", self.settings.gemini_model)
        data = self._call_gemini(prompt)
        return self._parse_plot(data, source_text)

    def _call_gemini(self, prompt: str) -> Dict[str, Any]:
        response = self.client.models.generate_content(
            model=self.settings.gemini_model,
            contents=prompt,
            request_options={"timeout": self.settings.request_timeout},
        )
        return response

    def _parse_plot(self, response: Any, source_text: str) -> Plot:
        """Extract JSON text from the Gemini response and parse into a Plot."""
        text = getattr(response, "text", None)
        if not text and getattr(response, "candidates", None):
            try:
                text = response.candidates[0].content.parts[0].text
            except Exception as exc:  # noqa: BLE001
                raise RuntimeError("Unexpected Gemini response format.") from exc

        if not text:
            raise RuntimeError("Gemini response contained no text to parse.")

        logger.debug("Gemini raw text: %s", text)
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Gemini response was not valid JSON.") from exc

        panels = self._panels_from_json(data.get("panels", []))
        if len(panels) != 4:
            logger.warning("Expected 4 panels, got %d. Proceeding anyway.", len(panels))

        return Plot(source_text=source_text, panels=panels, notes=data.get("notes"))

    @staticmethod
    def _panels_from_json(panels_data: List[Dict[str, Any]]) -> List[Panel]:
        panels: List[Panel] = []
        for item in panels_data:
            panels.append(
                Panel(
                    title=str(item.get("title", "")).strip(),
                    beat=str(item.get("beat", "")).strip(),
                    visual=str(item.get("visual", "")).strip(),
                )
            )
        return panels

    @staticmethod
    def _sample_plot(source_text: str) -> Plot:
        panels = [
            Panel(
                title="Intro",
                beat="A character confronts the main problem from the source text.",
                visual="Close-up, concerned face with the setting visible.",
            ),
            Panel(
                title="Build",
                beat="They try a straightforward approach that almost works.",
                visual="Medium shot, simple action with a small obstacle shown.",
            ),
            Panel(
                title="Twist",
                beat="An unexpected angle changes the situation.",
                visual="Dynamic angle, reaction shots, emphasize contrast.",
            ),
            Panel(
                title="Conclusion",
                beat="Resolution with a light punchline or takeaway.",
                visual="Wide shot with relaxed expressions and a clear result.",
            ),
        ]
        return Plot(source_text=source_text, panels=panels, notes="Sample dry-run plot.")
