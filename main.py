#!/usr/bin/env python3
"""Entrypoint for news-image-20261127 (Python standard library only).

Copies the entry.png shipped beside this file to the output directory:
$MAKEFUN_OUTPUT_DIR when set, otherwise /output. The file is named
entry.png either way.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
