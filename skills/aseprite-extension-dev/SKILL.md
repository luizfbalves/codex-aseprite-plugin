---
name: aseprite-extension-dev
description: Build Aseprite Lua scripts and installable .aseprite-extension packages. Use when the user asks for Aseprite scripts, plugins, extensions, menu commands, dialogs, sprite automation, export helpers, or Lua code targeting the Aseprite scripting API.
---

# Aseprite Extension Development

Use this skill when creating or editing Aseprite Lua scripts or Aseprite extension packages.

## Core Model

- Aseprite scripting uses Lua.
- Aseprite extensions are folders with a `package.json` manifest and one or more Lua scripts.
- `package.json` contributes scripts with `contributes.scripts[]`.
- A packaged extension is a zip archive renamed with the `.aseprite-extension` suffix.
- Aseprite menu integration is implemented in Lua with `init(plugin)` and `plugin:newCommand{...}`.
- `plugin.preferences` is a Lua table persisted across Aseprite sessions.
- Dialog-based UI is built with `Dialog()`, then widgets such as `:entry`, `:button`, `:check`, `:combobox`, `:number`, and `:slider`.

## Workflow

1. Confirm whether the user wants a one-off script or an installable extension.
2. For a one-off script, create a focused `.lua` file that can run from Aseprite's script folder.
3. For an extension, create at least:
   - `package.json`
   - `main.lua`
   - `README.md`
4. Use `plugin:newCommand` for commands that should appear in menus or keyboard shortcut lists.
5. Use `onenabled` when the command requires an active sprite, selection, layer, cel, or document state.
6. Use `app.transaction(function() ... end)` around sprite mutations when the operation should be undoable as one action.
7. Call `app.refresh()` after direct image or sprite changes that should be visible immediately.
8. Package by zipping extension contents and renaming the archive to `.aseprite-extension`.

## Starter Command Pattern

```lua
local function hasSprite()
  return app.sprite ~= nil
end

local function runCommand()
  local sprite = app.sprite
  if not sprite then
    app.alert("Open a sprite before running this command.")
    return
  end

  app.transaction(function()
    -- Modify sprite, layers, frames, cels, image data, palettes, tags, or slices here.
  end)

  app.refresh()
end

function init(plugin)
  plugin:newCommand{
    id="ExampleCommand",
    title="Example Command",
    group="file_scripts",
    onclick=runCommand,
    onenabled=hasSprite
  }
end

function exit(plugin)
end
```

## Dialog Pattern

```lua
local dlg = Dialog{ title="Aseprite Tool" }
dlg:entry{ id="name", label="Name:", text="Untitled", focus=true }
dlg:button{ id="ok", text="OK" }
dlg:button{ id="cancel", text="Cancel" }
dlg:show()

local data = dlg.data
if data.ok then
  app.alert("Name: " .. data.name)
end
```

## Local Helper

Use the bundled scaffold script when a user wants a starter extension:

```bash
python3 plugins/aseprite/scripts/create_aseprite_extension.py my-extension --output ./dist
```

Add `--package` to also write a `.aseprite-extension` archive.

## API References

- Main API: https://www.aseprite.org/api/
- Plugin API: https://www.aseprite.org/api/plugin
- Dialog API: https://www.aseprite.org/api/dialog
