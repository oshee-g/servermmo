package ru.servermmo.hudlayout;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

/**
 * Transparent in-game HUD move mode. There is deliberately no mock canvas,
 * toolbox, or replacement HUD: the original game HUD remains visible below a
 * thin selection frame, and mouse drags edit the selected real HUD layer.
 */
public final class HudEditorScreen extends Screen {
    private HudPart selected = HudPart.ACTIONBAR;
    private boolean dragging;

    public HudEditorScreen() {
        super(Component.literal("HUD move mode"));
    }

    @Override
    protected void init() {
        // No buttons or background: the HUD itself is the editor surface.
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float delta) {
        // Keep the underlying HUD untouched and visible. Drawing only a thin
        // outline makes the selected game's own element the drag handle.
        drawSelection(graphics);
        super.extractRenderState(graphics, mouseX, mouseY, delta);
    }

    private void drawSelection(GuiGraphicsExtractor graphics) {
        Bounds bounds = boundsFor(selected, width, height).transformed(
                HudLayoutConfig.get(selected), width, height);
        int color = 0xFFFFD34E;
        graphics.fill(bounds.left, bounds.top, bounds.right, bounds.top + 1, color);
        graphics.fill(bounds.left, bounds.bottom - 1, bounds.right, bounds.bottom, color);
        graphics.fill(bounds.left, bounds.top, bounds.left + 1, bounds.bottom, color);
        graphics.fill(bounds.right - 1, bounds.top, bounds.right, bounds.bottom, color);
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        if (super.mouseClicked(event, doubleClick)) return true;
        if (event.button() != 0) return true;

        HudPart target = hitTest(event.x(), event.y());
        if (target != null) {
            selected = target;
            dragging = true;
        }
        // Consume clicks even outside the HUD so edit mode never attacks or
        // interacts with the world behind the transparent screen.
        return true;
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double deltaX, double deltaY) {
        if (!dragging) return super.mouseDragged(event, deltaX, deltaY);
        HudLayoutConfig.Transform transform = HudLayoutConfig.get(selected);
        transform.x = clamp(transform.x + (float) deltaX, -2000.0f, 2000.0f);
        transform.y = clamp(transform.y + (float) deltaY, -2000.0f, 2000.0f);
        return true;
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        boolean wasDragging = dragging;
        dragging = false;
        if (wasDragging) HudLayoutConfig.save();
        return super.mouseReleased(event) || wasDragging;
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        HudPart target = hitTest(mouseX, mouseY);
        if (target != null) {
            selected = target;
            HudLayoutConfig.Transform transform = HudLayoutConfig.get(selected);
            transform.scale = clamp(transform.scale + (verticalAmount > 0 ? 0.1f : -0.1f), 0.25f, 3.0f);
            HudLayoutConfig.save();
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, horizontalAmount, verticalAmount);
    }

    private HudPart hitTest(double mouseX, double mouseY) {
        // Test likely ServerMMO resource-pack objects before nearby vanilla
        // layers, so their custom bar/icons area is selectable as one HUD item.
        HudPart[] order = {
                HudPart.ACTIONBAR, HudPart.BOSS_BAR, HudPart.HOTBAR,
                HudPart.HEALTH, HudPart.FOOD, HudPart.ARMOR, HudPart.AIR,
                HudPart.MOUNT_HEALTH, HudPart.INFO_BAR, HudPart.XP_LEVEL,
                HudPart.CROSSHAIR, HudPart.SCOREBOARD, HudPart.PLAYER_LIST, HudPart.CHAT
        };
        for (HudPart part : order) {
            Bounds bounds = boundsFor(part, width, height).transformed(
                    HudLayoutConfig.get(part), width, height);
            if (bounds.contains(mouseX, mouseY)) return part;
        }
        return null;
    }

    private static Bounds boundsFor(HudPart part, int screenWidth, int screenHeight) {
        int cx = screenWidth / 2;
        int cy = screenHeight / 2;
        int w = screenWidth;
        int h = screenHeight;
        return switch (part) {
            case HOTBAR -> new Bounds(cx - 100, h - 54, cx + 100, h - 3);
            // ServerMMO resource-pack health/energy/status/ability glyphs are
            // emitted in the action-bar HUD layer around the hotbar anchor.
            case ACTIONBAR -> new Bounds(cx - 285, h - 103, cx + 285, h - 52);
            // ServerMMO's three resource-pack panel rows are sent as boss bars.
            case BOSS_BAR -> new Bounds(cx - 220, 0, cx + 220, 105);
            case HEALTH, ARMOR -> new Bounds(cx - 104, h - 54, cx - 3, h - 25);
            case FOOD -> new Bounds(cx + 3, h - 54, cx + 104, h - 25);
            case AIR, MOUNT_HEALTH -> new Bounds(cx - 104, h - 83, cx + 104, h - 50);
            case INFO_BAR -> new Bounds(cx - 92, h - 34, cx + 92, h - 17);
            case XP_LEVEL -> new Bounds(cx - 24, h - 54, cx + 24, h - 35);
            case CROSSHAIR -> new Bounds(cx - 10, cy - 10, cx + 10, cy + 10);
            case SCOREBOARD -> new Bounds(w - 230, cy - 130, w, cy + 130);
            case PLAYER_LIST -> new Bounds(cx - 230, 0, cx + 230, h / 2);
            case CHAT -> new Bounds(0, h - 190, Math.min(340, w / 2), h - 40);
        };
    }

    private static float clamp(float value, float min, float max) {
        return Math.max(min, Math.min(max, value));
    }

    private record Bounds(int left, int top, int right, int bottom) {
        boolean contains(double x, double y) {
            return x >= left && x <= right && y >= top && y <= bottom;
        }

        Bounds transformed(HudLayoutConfig.Transform transform, int screenWidth, int screenHeight) {
            float scale = transform.sanitized().scale;
            float cx = screenWidth / 2.0f;
            float cy = screenHeight / 2.0f;
            return new Bounds(
                    Math.round(cx + transform.x + (left - cx) * scale),
                    Math.round(cy + transform.y + (top - cy) * scale),
                    Math.round(cx + transform.x + (right - cx) * scale),
                    Math.round(cy + transform.y + (bottom - cy) * scale));
        }
    }

    @Override
    public void onClose() {
        HudLayoutConfig.save();
        Minecraft.getInstance().gui.setScreen(null);
    }
}
