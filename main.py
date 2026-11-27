#!/usr/bin/env python3
"""Copy the pre-rendered entry image to the grader output directory.

Stdlib only (os, shutil): the grader runs with no third-party packages,
so this program relies only on the standard library. Pillow and NumPy are
build-time only (gen.py) and are never used here. The image itself is
rendered at build time by gen.py, and this file only moves those bytes
to the output directory.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")


def main():
    # The output directory comes from the environment; default "out"
    # keeps local runs working without any setup.
    out_dir = os.path.dirname(DST)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, DST)


if __name__ == "__main__":
    main()
