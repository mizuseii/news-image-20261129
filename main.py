#!/usr/bin/env python3
"""Entrypoint for the news-image-20261129 entry.

Copies the vendored entry.png (drawn at build time by draw_news.py, which
lives in this repository) to the output directory the grader provides.
No network, no randomness: two runs write identical bytes.
"""

import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
