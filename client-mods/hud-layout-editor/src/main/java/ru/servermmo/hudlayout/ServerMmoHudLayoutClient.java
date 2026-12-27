package ru.servermmo.hudlayout;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.resources.Identifier;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;

public final class ServerMmoHudLayoutClient implements ClientModInitializer {
    private static KeyMapping openEditor;

    @Override
    public void onInitializeClient() {
        HudLayoutConfig.load();

        KeyMapping.Category category = KeyMapping.Category.register(
                Identifier.fromNamespaceAndPath("servermmo_hud_layout", "general"));
        openEditor = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.servermmo_hud_layout.open_editor",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_O,
                category));

        // Wrap the real vanilla elements instead of drawing duplicate HUD widgets.
        // These transforms are client-local and touch no networking or server state.
        for (HudPart part : HudPart.values()) {
            if (part.vanillaLayer == null) continue;
            HudElementRegistry.replaceElement(part.vanillaLayer, original -> (graphics, deltaTracker) -> {
                HudLayoutConfig.Transform transform = HudLayoutConfig.get(part).sanitized();
                graphics.pose().pushMatrix();
                float centerX = graphics.guiWidth() / 2.0f;
                float centerY = graphics.guiHeight() / 2.0f;
                graphics.pose().translate(centerX + transform.x, centerY + transform.y);
                graphics.pose().scale(transform.scale);
                graphics.pose().translate(-centerX, -centerY);
                try {
                    original.extractRenderState(graphics, deltaTracker);
                } finally {
                    graphics.pose().popMatrix();
                }
            });
        }

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (openEditor.consumeClick()) {
                if (client.player != null) {
                    client.gui.setScreen(new HudEditorScreen());
                }
            }
        });
    }
}
