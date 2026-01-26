"""CLI entry point."""

import sys

from .app import app


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    sys.exit(main())
