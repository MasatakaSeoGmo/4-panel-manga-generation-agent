from textwrap import dedent


PLOT_PROMPT = dedent(
    """
    You are a 4-panel manga story architect. Create a concise plot in the Kishotenketsu pattern
    (intro, development, twist, conclusion) following these best practices:
    - Keep one clear message and avoid parallel subplots.
    - Make characters and roles explicit (e.g., "researcher", "assistant", "robot").
    - Ensure a visible action or contrast in each panel; highlight the "turn" in panel 3.
    - Use visual hooks to help the image model (emotion, camera angle, props).
    - Keep it family-friendly and safe.

    Return JSON with the structure:
    {{
      "notes": "overall tone or style",
      "panels": [
        {{"title": "Intro", "beat": "what happens", "visual": "visual guidance"}},
        ...
      ]
    }}

    Source text:
    \"\"\"{source_text}\"\"\"
    """
).strip()
