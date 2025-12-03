import argparse
from pathlib import Path

from src.config import Settings
from src.pipeline import MangaPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="4-panel manga generation pipeline.")
    parser.add_argument(
        "--text",
        type=str,
        help="Source text to base the 4-panel manga on.",
    )
    parser.add_argument(
        "--text-file",
        type=Path,
        help="Path to a file containing the source text.",
    )
    args = parser.parse_args()

    if not args.text and not args.text_file:
        raise SystemExit("Provide --text or --text-file.")

    source_text = args.text or args.text_file.read_text(encoding="utf-8")

    settings = Settings()
    pipeline = MangaPipeline(settings)
    result = pipeline.run(source_text)

    print("Run complete.")
    print(f"Run ID: {result.run_id}")
    print(f"Plot: {result.plot_path}")
    print("Images:")
    for path in result.image_paths:
        print(f"  - {path}")
    print(f"Log: {result.log_path}")
    print(f"Viewer: {settings.outputs_dir}/{result.run_id}.html")


if __name__ == "__main__":
    main()
