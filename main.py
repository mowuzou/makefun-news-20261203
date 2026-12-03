#!/usr/bin/env python3
"""make.fun bounty entry: 'Sum up 3 December 2026's world news in one image'.

The entry image (entry.png, 1024x1024, 39 dated stories in 6 regions) is held
in this repository; this program copies it to /output/entry.png, as the
bounty allows ("the simplest program copies an image the repository holds").

The image was rendered by generate_news_image.py (pure Python + Pillow, from
an audited list of 39 stories, each checked against reporting dated
3 Dec 2026). Pure standard library here: no network, no dependencies, and
both runs write the same bytes by construction.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"


def main():
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    print(f"Wrote {DST} ({os.path.getsize(DST)} bytes)")


if __name__ == "__main__":
    main()
