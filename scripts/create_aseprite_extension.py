#!/usr/bin/env python3
"""Create and optionally package a starter Aseprite extension."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path


def normalize_name(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-")
    normalized = re.sub(r"-{2,}", "-", normalized)
    return normalized.lower()


def title_from_name(value: str) -> str:
    return " ".join(part.capitalize() for part in re.split(r"[-_]+", value) if part)


def build_package_json(name: str, display_name: str) -> dict:
    return {
        "name": name,
        "displayName": display_name,
        "description": f"{display_name} commands for Aseprite.",
        "version": "0.1.0",
        "author": {
            "name": "[TODO: Author Name]",
            "email": "[TODO: author@example.com]",
            "url": "[TODO: https://example.com/]",
        },
        "contributors": [],
        "publisher": "[TODO: publisher]",
        "license": "MIT",
        "categories": ["Scripts"],
        "contributes": {
            "scripts": [
                {"path": "./main.lua"},
            ],
        },
    }


def build_lua(display_name: str) -> str:
    command_id = re.sub(r"[^A-Za-z0-9]+", "", display_name) + "Command"
    return f"""local function hasSprite()
  return app.sprite ~= nil
end

local function runCommand()
  local sprite = app.sprite
  if not sprite then
    app.alert("Open a sprite before running {display_name}.")
    return
  end

  app.transaction(function()
    -- Add sprite, layer, frame, cel, palette, tag, or slice edits here.
  end)

  app.refresh()
end

function init(plugin)
  if plugin.preferences.runCount == nil then
    plugin.preferences.runCount = 0
  end

  plugin:newCommand{{
    id="{command_id}",
    title="{display_name}",
    group="file_scripts",
    onclick=function()
      plugin.preferences.runCount = plugin.preferences.runCount + 1
      runCommand()
    end,
    onenabled=hasSprite
  }}
end

function exit(plugin)
end
"""


def write_text(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"{path} already exists. Use --force to overwrite.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, payload: dict, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"{path} already exists. Use --force to overwrite.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def package_extension(extension_dir: Path, package_path: Path, force: bool) -> None:
    if package_path.exists() and not force:
        raise FileExistsError(f"{package_path} already exists. Use --force to overwrite.")

    with zipfile.ZipFile(package_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(extension_dir.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(extension_dir))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Extension name. Normalized to lowercase hyphen-case.")
    parser.add_argument("--output", default=".", help="Directory where the extension folder is created.")
    parser.add_argument("--display-name", help="Aseprite displayName. Defaults to a title-cased name.")
    parser.add_argument("--package", action="store_true", help="Also create a .aseprite-extension archive.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing generated files.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    name = normalize_name(args.name)
    if not name:
        raise ValueError("Extension name must contain at least one letter or number.")

    display_name = args.display_name or title_from_name(name)
    output_dir = Path(args.output).expanduser().resolve()
    extension_dir = output_dir / name
    extension_dir.mkdir(parents=True, exist_ok=True)

    write_json(extension_dir / "package.json", build_package_json(name, display_name), args.force)
    write_text(extension_dir / "main.lua", build_lua(display_name), args.force)
    write_text(
        extension_dir / "README.md",
        f"# {display_name}\n\nInstall from Aseprite with `Edit > Preferences > Extensions > Add Extension`.\n",
        args.force,
    )

    print(f"Created Aseprite extension: {extension_dir}")

    if args.package:
        package_path = output_dir / f"{name}.aseprite-extension"
        package_extension(extension_dir, package_path, args.force)
        print(f"Packaged extension: {package_path}")


if __name__ == "__main__":
    main()
