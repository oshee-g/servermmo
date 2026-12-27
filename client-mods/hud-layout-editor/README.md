# ServerMMO HUD Layout Editor (Fabric 26.3)

Client-only Fabric mini-mod. It wraps the real vanilla HUD layers using Fabric's 26.3 `HudElementRegistry`, so the original layer is still rendered; the mod only applies a local translation and scale. No packets, server commands, or server-side installation are used.

## Build

Requirements: JDK 25 and Gradle 9.x (or a compatible Fabric Loom installation).

```sh
gradle build
```

The distributable jar is written to `build/libs/servermmo-hud-layout-editor-0.1.0.jar`.

## Install

1. Install Fabric Loader for Minecraft 26.3 and Fabric API `0.170.0+26.3`.
2. Copy the mod jar into the client's `mods` folder.
3. Join a world/server and press **O** (rebindable in Controls) to open the editor.
4. Choose a layer on the left. Drag inside the preview canvas to change its position; use the mouse wheel or the size buttons to scale it. Press **Done** to save and close.

Settings are stored locally in `config/servermmo-hud-layout.json`. “Reset all” restores default transforms. The editor includes hotbar, health, hunger, armor, air, mount health, experience bar/level, crosshair, boss bar, action bar, scoreboard, player list, and chat. The action-bar layer is where many server plugins—including ServerMMO HUD messages—render their HUD text; that whole action-bar layer moves/scales as one object.

### Transform behavior

Position is a translation in GUI-scaled pixels from the layer's vanilla position. Scale is applied around the center of the screen to that layer's extracted render state. Individual entries do not affect other HUD layers. The editor's canvas is an illustrative mock preview; actual vanilla/server HUD content is rendered when the screen is closed, using the saved transform. As with other client HUD layout mods, another mod that also replaces the same vanilla HUD layer may conflict.

This folder is a standalone client mod, not a Paper plugin. Do not place it on the server.
