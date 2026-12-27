package ru.servermmo.hudlayout;

import net.minecraft.resources.Identifier;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;

/** Independently transformable vanilla HUD layers. */
public enum HudPart {
    HOTBAR("hotbar", VanillaHudElements.HOTBAR),
    HEALTH("health", VanillaHudElements.HEALTH_BAR),
    FOOD("food", VanillaHudElements.FOOD_BAR),
    ARMOR("armor", VanillaHudElements.ARMOR_BAR),
    AIR("air", VanillaHudElements.AIR_BAR),
    MOUNT_HEALTH("mount", VanillaHudElements.MOUNT_HEALTH),
    INFO_BAR("xp bar", VanillaHudElements.INFO_BAR),
    XP_LEVEL("xp text", VanillaHudElements.EXPERIENCE_LEVEL),
    CROSSHAIR("crosshair", VanillaHudElements.CROSSHAIR),
    BOSS_BAR("boss bar", VanillaHudElements.BOSS_BAR),
    ACTIONBAR("action bar", VanillaHudElements.OVERLAY_MESSAGE),
    SCOREBOARD("scoreboard", VanillaHudElements.SCOREBOARD),
    PLAYER_LIST("player list", VanillaHudElements.PLAYER_LIST),
    CHAT("chat", VanillaHudElements.CHAT),
    PREVIEW_PANEL("ServerMMO panel preview", null),
    PREVIEW_STATUS("ServerMMO health and energy preview", null),
    PREVIEW_SKILLS("ServerMMO ability preview", null);

    public final String label;
    public final Identifier vanillaLayer;

    HudPart(String label, Identifier vanillaLayer) {
        this.label = label;
        this.vanillaLayer = vanillaLayer;
    }
}
