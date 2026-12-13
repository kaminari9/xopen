#!/usr/bin/env python3
"""Shrink the directory's brand logos.

Cards render these at 38px but some source files are 15–21 KB icons meant for
other purposes. We emit a 76px (2x) WebP next to each original — originals are
kept so a better source can always be re-derived.

Usage: python3 scripts/optimize_brand_logos.py [--apply]
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BRANDS = ROOT / "assets" / "brands"
TARGET_PX = 76  # 38px @2x
SKIP_SUFFIXES = {".svg", ".webp"}  # SVG 已经很小且能无损缩放


def referenced_logos() -> set[str]:
    data = json.loads((ROOT / "data" / "open-family.json").read_text(encoding="utf-8"))
    return {entry["logo"] for entry in data["entries"]}


def convert(source: Path) -> tuple[Path, int, int] | None:
    target = source.with_suffix(".webp")
    try:
        with Image.open(source) as image:
            image = image.convert("RGBA")
            image.thumbnail((TARGET_PX, TARGET_PX), Image.LANCZOS)
            canvas = Image.new("RGBA", image.size, (0, 0, 0, 0))
            canvas.paste(image, (0, 0), image)
            canvas.save(target, "WEBP", quality=88, method=6)
    except Exception as exc:  # 破图或不支持的格式，保持原样
        print(f"  ! {source.name}: {exc}")
        return None
    return target, source.stat().st_size, target.stat().st_size


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="改写 data/open-family.json 指向 webp")
    args = parser.parse_args()

    logos = referenced_logos()
    before = after = 0
    mapping: dict[str, str] = {}

    for logo in sorted(logos):
        source = ROOT / logo.lstrip("/")
        if not source.exists() or source.suffix.lower() in SKIP_SUFFIXES:
            if source.exists():
                before += source.stat().st_size
                after += source.stat().st_size
            continue
        result = convert(source)
        if not result:
            continue
        target, size_before, size_after = result
        before += size_before
        after += size_after
        if size_after < size_before:
            mapping[logo] = "/" + str(target.relative_to(ROOT))
        else:  # 转换没变小就别换
            target.unlink()
            print(f"  = {source.name}: webp 更大，保留原图")

    print(f"{len(mapping)} logos converted · {before/1024:.0f} KB → {after/1024:.0f} KB")

    if args.apply and mapping:
        path = ROOT / "data" / "open-family.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        changed = 0
        for entry in payload["entries"]:
            if entry["logo"] in mapping:
                entry["logo"] = mapping[entry["logo"]]
                changed += 1
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"data/open-family.json: {changed} entries now point at webp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
