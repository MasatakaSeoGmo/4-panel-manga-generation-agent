from pathlib import Path
from typing import List


def render_html(run_id: str, images: List[Path], destination: Path) -> Path:
    """Create a simple vertical viewer HTML for the 4-panel manga."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    rel_images = [img.relative_to(destination.parent) for img in images]
    items = "\n".join(
        f'<div class="panel"><img src="{path.as_posix()}" alt="panel" /></div>'
        for path in rel_images
    )
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>4-Panel Manga Run {run_id}</title>
  <style>
    body {{
      font-family: sans-serif;
      background: linear-gradient(180deg, #f7f9fb 0%, #ffffff 100%);
      color: #0f172a;
      margin: 0;
      padding: 24px;
      display: flex;
      justify-content: center;
    }}
    .container {{
      width: min(720px, 100%);
    }}
    .panel {{
      margin-bottom: 20px;
      box-shadow: 0 12px 32px rgba(0,0,0,0.08);
      border-radius: 12px;
      overflow: hidden;
      background: #fff;
    }}
    img {{
      width: 100%;
      display: block;
    }}
    h1 {{
      text-align: center;
      margin-bottom: 24px;
      letter-spacing: 0.5px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <h1>4-Panel Manga</h1>
    {items}
  </div>
</body>
</html>
"""
    destination.write_text(html, encoding="utf-8")
    return destination
