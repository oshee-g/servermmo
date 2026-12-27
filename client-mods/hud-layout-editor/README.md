# ServerMMO HUD Layout Editor (Fabric 26.3)

Client-only Fabric mod. It wraps real HUD render layers with Fabric's 26.3 `HudElementRegistry`, so Minecraft still draws the active HUD; the mod stores local position/scale settings and does not send them to a server.

The mod jar bundles the original `resourcepack/assets/servermmo` font definition and PNG atlases from this repository. If a ServerMMO server resource pack is loaded, its same-namespace resources take precedence according to Minecraft's pack order; in singleplayer the bundled copies are available as the fallback.

## Build

Requirements: JDK 25 and Gradle 9.9+ (or compatible Fabric Loom).

```sh
gradle build
```

The distributable jar is written to `build/libs/servermmo-hud-layout-editor-0.1.0.jar`.

## Install and use

1. Install Fabric Loader for Minecraft 26.3 and Fabric API `0.170.0+26.3`.
2. Copy the mod jar into the client's `mods` folder.
3. In a world, press **O** (rebindable in Controls). The editor is a transparent screen over the game HUD; there is no mock canvas or toolbox.
4. Left-click a HUD layer and drag to move it. The selected layer is outlined. Scroll over a layer to scale it. **Esc** saves and leaves edit mode.

Settings are stored locally in `config/servermmo-hud-layout.json`. Changes are client-only.

## Current grouping limitation

The ServerMMO panel rows are sent as three boss bars and are currently edited through the boss-bar layer. The health/energy bars, combat stats and ability glyphs are currently sent together in a single action-bar component by the server plugin; the editor therefore moves/scales that action-bar group as a whole. Independent manipulation of each glyph group still needs client-side extraction/rendering of that composite text and is not implemented yet.

This is a client mod, not a Paper plugin. Do not install it on the server.
