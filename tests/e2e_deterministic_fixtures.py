"""Generate fixture PDFs using only structured data and deterministic rendering."""

from e2e_character_fixtures import main


if __name__ == "__main__":
    raise SystemExit(main(model_assisted=False))
