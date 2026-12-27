# ServerMMO HUD Layout Editor (Fabric 26.3)

Client-only Fabric mod. It wraps actual HUD render layers with Fabric's 26.3 `HudElementRegistry`, so Minecraft still renders the game HUD and the mod only applies local position/scale transforms. No packets, server commands, or server-side installation are used.

## Build

Requirements: JDK 25 and Gradle 9.9+ (or a compatible Fabric Loom installation).

```sh
gradle build
```

The distributable jar is written to `build/libs/servermmo-hud-layout-editor-0.1.0.jar`.

## Install and use

1. Install Fabric Loader for Minecraft 26.3 and Fabric API `0.170.0+26.3`.
2. Copy the mod jar into the client's `mods` folder.
3. In a world, press **O** (rebindable in Controls). The editor is a transparent screen over the real game HUD; it has no fake canvas or toolbox.
4. Left-click an actual HUD area and drag it. The selected layer has a thin outline. Scroll over a HUD area to change its scale. Press **Esc** to save and leave edit mode.

Settings are stored locally in `config/servermmo-hud-layout.json`. The HUD layer transforms are applied client-side around the screen center. A layer absent from the current scene can still be selected by clicking its usual screen area.

### Resource-pack scope

The ServerMMO panel is sent through the boss-bar layer. Its three rows currently share that vanilla render layer. The ServerMMO status bars, combat stats, ability icons and center ability are encoded together in one action-bar string by the server plugin, so this mod currently treats that combined action-bar as one draggable/scalable object; it cannot move the embedded glyphs independently yet. Splitting those into independent client-editable parts requires an additional client-side renderer for the resource-pack glyph stream.

This folder is a standalone client mod, not a Paper plugin. Do not place it on the server.
