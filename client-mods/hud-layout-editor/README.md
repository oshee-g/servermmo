# ServerMMO HUD Layout Editor (Fabric 26.3)

Client-only Fabric mod. It wraps real HUD render layers with Fabric's 26.3 `HudElementRegistry`, so Minecraft still draws the active HUD; the mod stores local position/scale settings and does not send them to a server.

The mod jar bundles the original ServerMMO PNG atlases plus the complete font mapping as inert source data. To keep Minecraft's global font reload lightweight, its active `servermmo:hud` font registers only the six providers needed by the offline sample; the full 2,642-provider mapping is not auto-loaded. If a ServerMMO server resource pack is loaded, its same-namespace font/resources take precedence according to Minecraft's pack order.

## Build

Requirements: JDK 25 and Gradle 9.9+ (or compatible Fabric Loom).

```sh
gradle build
```

The distributable jar is written to `build/libs/servermmo-hud-layout-editor-0.1.0.jar`.

## Install and use

1. Install Fabric Loader for Minecraft 26.3 and Fabric API `0.170.0+26.3`.
2. Copy the mod jar into the client's `mods` folder.
3. In a world, press **O** (rebindable in Controls). The editor opens as a transparent overlay over the live game.
4. Click **Мастерская** to open the PNG catalog. Click any tile to place that resource-pack image in the center of the screen. Hover to outline it; left-click and drag to move; scroll over it to resize. Right-click a placed image to remove it. **Esc** saves and leaves edit mode.

Settings are stored locally in `config/servermmo-hud-layout.json`. Changes are client-only.

## Workshop and scope

The workshop reads the bundled PNGs from `assets/servermmo/textures/font` and offers each original atlas as a separate placed image. Positions and scales are stored locally in `config/servermmo-hud-layout.json`; they are only a visual composition and do not alter live ServerMMO messages. PNGs are atlas sheets where applicable, not extracted individual glyphs.

This is a client mod, not a Paper plugin. Do not install it on the server.
