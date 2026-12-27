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
3. In a world, press **O** (rebindable in Controls). The editor is transparent over the live game HUD and also draws an offline ServerMMO preview from the bundled original font glyphs, so it can be tried in singleplayer without the Paper plugin.
4. In the preview, hover over the top panel, status bars, or ability icons to highlight that group; left-click and drag it to move. If you click empty space, the nearest preview group becomes the drag target. Scroll over a group to scale it. The editor does not draw a screen background. **Esc** saves and leaves edit mode.

Settings are stored locally in `config/servermmo-hud-layout.json`. Changes are client-only.

## Preview versus live ServerMMO HUD

The offline preview uses the original bundled ServerMMO font glyphs and sample values (Mira, level 42, health 75/100, energy 63/100). It is a visual positioning aid, not live character data. Its panel, status group, and ability row can be adjusted independently in singleplayer.

When connected to a ServerMMO server, the real panel rows arrive as boss bars, while health/energy, combat stats, and ability glyphs arrive together in one action-bar component. The offline preview does not split or reposition that server-sent composite; live independent manipulation still requires client-side extraction/rendering of the composite message.

This is a client mod, not a Paper plugin. Do not install it on the server.
