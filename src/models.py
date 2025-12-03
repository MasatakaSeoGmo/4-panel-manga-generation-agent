from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Panel:
    """Single panel description."""

    title: str
    beat: str  # What happens in this panel.
    visual: str  # Visual guidance for the image model.


@dataclass
class Plot:
    """Plot for a 4-panel manga."""

    source_text: str
    panels: List[Panel] = field(default_factory=list)
    notes: Optional[str] = None  # Extra guidance or tone.


@dataclass
class GenerationResult:
    """Result paths from a generation run."""

    run_id: str
    plot: Plot
    plot_path: str
    image_paths: List[str]
    log_path: str
