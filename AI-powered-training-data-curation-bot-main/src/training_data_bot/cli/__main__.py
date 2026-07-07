"""Allow running the CLI package with `python -m training_data_bot.cli`.

This module delegates to the Typer app defined in `__init__.py` so the package
can be executed as a module (PEP 338).
"""
from . import app


def main():
    # Typer app is callable
    app()


if __name__ == "__main__":
    main()
