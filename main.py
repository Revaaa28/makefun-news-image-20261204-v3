"""Entry point for the make.fun news-image-20261204 submission.

The poster (entry.png) is pre-rendered by draw.py and committed to this
repository. The grading environment has no Pillow, so this program uses
only the Python standard library: it copies the committed image into the
output directory the runner provides.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    print("wrote", target)


if __name__ == "__main__":
    main()
