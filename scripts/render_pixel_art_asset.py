#!/usr/bin/env python3
"""Render sparse pixel-grid JSON to an Aseprite-compatible PNG and Lua script."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def parse_color(value: str) -> tuple[int, int, int, int]:
    if value.lower() == "transparent":
        return (0, 0, 0, 0)

    match = re.fullmatch(r"#?([0-9a-fA-F]{6}|[0-9a-fA-F]{8})", value)
    if not match:
        raise ValueError(f"Unsupported color: {value}")

    raw = match.group(1)
    red = int(raw[0:2], 16)
    green = int(raw[2:4], 16)
    blue = int(raw[4:6], 16)
    alpha = int(raw[6:8], 16) if len(raw) == 8 else 255
    return (red, green, blue, alpha)


def color_to_hex(color: tuple[int, int, int, int]) -> str:
    red, green, blue, alpha = color
    if alpha == 255:
        return f"#{red:02X}{green:02X}{blue:02X}"
    return f"#{red:02X}{green:02X}{blue:02X}{alpha:02X}"


def load_asset(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    width = int(payload["width"])
    height = int(payload["height"])
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive.")

    for pixel in payload.get("pixels", []):
        x = int(pixel["x"])
        y = int(pixel["y"])
        if not 0 <= x < width or not 0 <= y < height:
            raise ValueError(f"Pixel coordinate out of bounds: ({x}, {y})")
        parse_color(pixel["color"])

    return payload


def render_png(payload: dict, png_path: Path) -> None:
    try:
        from PIL import Image
    except ImportError as exc:
        raise SystemExit("Pillow is required. Install with: python3 -m pip install Pillow") from exc

    width = int(payload["width"])
    height = int(payload["height"])
    pixel_size = int(payload.get("pixel_size", 16))
    background = parse_color(payload.get("background", "transparent"))

    image = Image.new("RGBA", (width, height), background)
    for pixel in payload.get("pixels", []):
        image.putpixel((int(pixel["x"]), int(pixel["y"])), parse_color(pixel["color"]))

    if pixel_size > 1:
        image = image.resize((width * pixel_size, height * pixel_size), Image.Resampling.NEAREST)

    png_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(png_path)


def lua_color(color: tuple[int, int, int, int]) -> str:
    red, green, blue, alpha = color
    return f"Color{{ r={red}, g={green}, b={blue}, a={alpha} }}"


def render_lua(payload: dict, lua_path: Path) -> None:
    width = int(payload["width"])
    height = int(payload["height"])
    name = payload.get("name", lua_path.stem)
    lines = [
        f"-- Generated Aseprite import script for {name}",
        f"local sprite = Sprite({width}, {height}, ColorMode.RGB)",
        "sprite.filename = \"\"",
        "local layer = sprite.layers[1]",
        f"layer.name = \"{name}\"",
        f"local image = Image({width}, {height}, ColorMode.RGB)",
    ]

    background = parse_color(payload.get("background", "transparent"))
    if background[3] > 0:
        lines.append(f"image:clear({lua_color(background)})")
    else:
        lines.append("image:clear()")

    for pixel in payload.get("pixels", []):
        color = parse_color(pixel["color"])
        lines.append(f"image:drawPixel({int(pixel['x'])}, {int(pixel['y'])}, {lua_color(color)})")

    lines.extend(
        [
            "sprite:newCel(layer, 1, image, Point(0, 0))",
            "app.sprite = sprite",
            "app.refresh()",
            "",
        ]
    )

    lua_path.parent.mkdir(parents=True, exist_ok=True)
    lua_path.write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Sparse pixel-grid JSON file.")
    parser.add_argument("--png", required=True, help="Output PNG path.")
    parser.add_argument("--lua", help="Optional output Aseprite Lua script path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = load_asset(Path(args.input))
    render_png(payload, Path(args.png))
    print(f"Wrote PNG: {Path(args.png).resolve()}")

    if args.lua:
        render_lua(payload, Path(args.lua))
        print(f"Wrote Lua: {Path(args.lua).resolve()}")


if __name__ == "__main__":
    main()
