package ru.servermmo.hudlayout;

import java.util.List;
import net.minecraft.resources.Identifier;

/** Original ServerMMO resource-pack PNGs offered by the in-game workshop. */
public final class HudWorkshopAssets {
    private static final List<Asset> ASSETS = List.of(
            new Asset("hud_ability.png", 160, 20),
            new Asset("hud_clan.png", 240, 240),
            new Asset("hud_clan_empty.png", 24, 24),
            new Asset("hud_clan_empty_offset.png", 24, 128),
            new Asset("hud_clan_offset.png", 240, 1280),
            new Asset("hud_digits.png", 144, 8),
            new Asset("hud_digits_basic.png", 96, 8),
            new Asset("hud_digits_inline.png", 192, 16),
            new Asset("hud_digits_inline_offset.png", 192, 128),
            new Asset("hud_digits_suffix.png", 48, 8),
            new Asset("hud_digits_suffix_offset.png", 48, 128),
            new Asset("hud_enemy_level.png", 24, 24),
            new Asset("hud_fade0.png", 96, 8),
            new Asset("hud_fade1.png", 96, 8),
            new Asset("hud_fade2.png", 96, 8),
            new Asset("hud_fade3.png", 96, 8),
            new Asset("hud_fade4.png", 96, 8),
            new Asset("hud_gear.png", 200, 20),
            new Asset("hud_hotbar_center.png", 64, 32),
            new Asset("hud_hotbar_center_digits_offset.png", 80, 128),
            new Asset("hud_hotbar_center_offset.png", 64, 128),
            new Asset("hud_hotbar_digits_fade_offset.png", 112, 640),
            new Asset("hud_hotbar_icons_offset.png", 240, 128),
            new Asset("hud_icons.png", 24, 8),
            new Asset("hud_letters.png", 32, 8),
            new Asset("hud_level.png", 240, 240),
            new Asset("hud_level_offset.png", 240, 1280),
            new Asset("hud_money.png", 144, 24),
            new Asset("hud_money_offset.png", 144, 128),
            new Asset("hud_panel.png", 512, 288),
            new Asset("hud_panel_offset.png", 512, 480),
            new Asset("hud_player_level.png", 104, 8),
            new Asset("hud_status_digits_white.png", 144, 8),
            new Asset("hud_status_energy_bar.png", 840, 170),
            new Asset("hud_status_energy_icon.png", 20, 20),
            new Asset("hud_status_health_bar.png", 840, 170),
            new Asset("hud_status_health_icon.png", 20, 20),
            new Asset("hud_text.png", 304, 144),
            new Asset("hud_text_offset.png", 304, 1152),
            new Asset("hud_text_small.png", 304, 144),
            new Asset("hud_text_small_offset.png", 304, 1152)
    );

    private HudWorkshopAssets() {}

    public static List<Asset> all() {
        return ASSETS;
    }

    public static Asset find(String fileName) {
        if (fileName == null) return null;
        for (Asset asset : ASSETS) {
            if (asset.fileName.equals(fileName)) return asset;
        }
        return null;
    }

    public record Asset(String fileName, int width, int height) {
        public Identifier texture() {
            return Identifier.fromNamespaceAndPath("servermmo", "textures/font/" + fileName);
        }

        public String label() {
            return fileName.replace(".png", "").replace('_', ' ');
        }
    }
}
