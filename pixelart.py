"""Entry point: python path/to/PixelArtTools/pixelart.py <build|capture|init> ..."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pixelart.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
