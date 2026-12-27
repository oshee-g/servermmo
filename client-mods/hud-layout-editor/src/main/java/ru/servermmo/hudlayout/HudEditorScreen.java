package ru.servermmo.hudlayout;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.Identifier;
import net.fabricmc.fabric.api.client.screen.v1.ScreenMouseEvents;

/**
 * Transparent HUD editor and offline preview. The real game HUD remains visible
 * below the bundled ServerMMO glyph preview; each sample group can be selected,
 * dragged, and scaled without requiring the server plugin.
 */
public final class HudEditorScreen extends Screen {
    private static final Identifier SERVERMMO_FONT = Identifier.fromNamespaceAndPath("servermmo", "hud");
    private static final int TEXT_WHITE = 0xFFFFFFFF;
    private static final Style SERVERMMO_STYLE = createServerMmoStyle();
    private HudPart selected = HudPart.PREVIEW_STATUS;
    private boolean dragging;
    private double previousMouseX;
    private double previousMouseY;

    public HudEditorScreen() {
        super(Component.literal("HUD move mode"));
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float delta) {
        // Explicitly suppress Screen's standard blurred menu background.
    }

    private void beginDrag(double mouseX, double mouseY) {
        HudPart target = hitTest(mouseX, mouseY);
        if (target == null) target = nearestPreviewPart(mouseX, mouseY);
        if (target != null) {
            selected = target;
            dragging = true;
            previousMouseX = mouseX;
            previousMouseY = mouseY;
        }
    }

    private void moveSelected(double mouseX, double mouseY, double deltaX, double deltaY) {
        double moveX = mouseX - previousMouseX;
        double moveY = mouseY - previousMouseY;
        if (moveX == 0.0 && deltaX != 0.0) moveX = deltaX;
        if (moveY == 0.0 && deltaY != 0.0) moveY = deltaY;
        previousMouseX = mouseX;
        previousMouseY = mouseY;
        HudLayoutConfig.Transform transform = HudLayoutConfig.get(selected);
        transform.x = clamp(transform.x + (float) moveX, -2000.0f, 2000.0f);
        transform.y = clamp(transform.y + (float) moveY, -2000.0f, 2000.0f);
    }

    @Override
    protected void init() {
        // Fabric creates ScreenMouseEvents during Screen initialization. Register
        // here (not in the constructor), after the per-screen events exist.
        ScreenMouseEvents.afterMouseClick(this).register((screen, event, consumed) -> {
            if (event.button() != 0) return consumed;
            beginDrag(event.x(), event.y());
            return true;
        });
        ScreenMouseEvents.afterMouseDrag(this).register((screen, event, horizontalAmount, verticalAmount, consumed) -> {
            if (!dragging) return consumed;
            moveSelected(event.x(), event.y(), horizontalAmount, verticalAmount);
            return true;
        });
        ScreenMouseEvents.afterMouseRelease(this).register((screen, event, consumed) -> {
            if (event.button() == 0 && dragging) {
                dragging = false;
                HudLayoutConfig.save();
                return true;
            }
            return consumed;
        });
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float delta) {
        // The real game remains visible underneath. In addition, draw an offline
        // ServerMMO sample using the bundled font glyphs so this can be tried in
        // a local singleplayer world without the Paper plugin.
        drawPreview(graphics, HudPart.PREVIEW_PANEL);
        drawPreview(graphics, HudPart.PREVIEW_STATUS);
        drawPreview(graphics, HudPart.PREVIEW_SKILLS);
        drawSelection(graphics);
    }

    private void drawSelection(GuiGraphicsExtractor graphics) {
        Bounds bounds = boundsFor(selected, width, height).transformed(
                HudLayoutConfig.get(selected), width, height);
        int color = 0xFFFFD34E;
        graphics.fill(bounds.left, bounds.top, bounds.right, bounds.bottom, 0x20FFD34E);
        graphics.fill(bounds.left, bounds.top, bounds.right, bounds.top + 2, color);
        graphics.fill(bounds.left, bounds.bottom - 2, bounds.right, bounds.bottom, color);
        graphics.fill(bounds.left, bounds.top, bounds.left + 2, bounds.bottom, color);
        graphics.fill(bounds.right - 2, bounds.top, bounds.right, bounds.bottom, color);
        graphics.text(Minecraft.getInstance().font, "Перетащи: " + selected.label,
                Math.max(2, bounds.left), Math.max(2, bounds.top - 12), color, true);
    }

    private void drawPreview(GuiGraphicsExtractor graphics, HudPart part) {
        HudLayoutConfig.Transform transform = HudLayoutConfig.get(part).sanitized();
        graphics.pose().pushMatrix();
        float cx = width / 2.0f;
        float cy = height / 2.0f;
        graphics.pose().translate(cx + transform.x, cy + transform.y);
        graphics.pose().scale(transform.scale);
        graphics.pose().translate(-cx, -cy);
        int center = width / 2;
        int screenBottom = height;
        switch (part) {
            case PREVIEW_PANEL -> {
                // Warrior-class panel glyph at the neutral vertical offset.
                drawHudGlyph(graphics, 0xFAD82, center - 128, 24);
                graphics.text(Minecraft.getInstance().font, "Mira   Уровень 42", center - 34, 42, TEXT_WHITE, false);
                graphics.text(Minecraft.getInstance().font, "Без клана     0/0", center - 34, 61, TEXT_WHITE, false);
                graphics.text(Minecraft.getInstance().font, "1200   35   8   240", center - 34, 80, TEXT_WHITE, false);
            }
            case PREVIEW_STATUS -> {
                int x = center - 275;
                int healthY = screenBottom - 110;
                int energyY = screenBottom - 86;
                drawHudGlyph(graphics, 0x10FCCA, x, healthY);
                drawHudGlyph(graphics, 0x10FD24, x + 25, healthY);
                graphics.text(Minecraft.getInstance().font, "75/100", x + 150, healthY + 4, TEXT_WHITE, false);
                drawHudGlyph(graphics, 0x10FCCB, x, energyY);
                drawHudGlyph(graphics, 0x10FD9B, x + 25, energyY);
                graphics.text(Minecraft.getInstance().font, "63/100", x + 150, energyY + 4, TEXT_WHITE, false);
            }
            case PREVIEW_SKILLS -> {
                int x = center + 104;
                int y = screenBottom - 83;
                for (int i = 0; i < 8; i++) drawHudGlyph(graphics, 0xE320 + i, x + i * 20, y);
            }
            default -> { }
        }
        graphics.pose().popMatrix();
    }

    private static Style createServerMmoStyle() {
        // Minecraft 26.3 wraps font identifiers in a FontDescription subtype.
        // Its resource-backed subtype can vary between mappings, so inspect the
        // sealed/nested types instead of silently drawing fallback tofu boxes.
        try {
            Method withFont = null;
            for (Method method : Style.class.getMethods()) {
                if (method.getName().equals("withFont") && method.getParameterCount() == 1) {
                    withFont = method;
                    break;
                }
            }
            if (withFont == null) {
                System.err.println("[ServerMMO HUD Layout] Style.withFont(FontDescription) was not found");
                return Style.EMPTY;
            }
            Class<?> descriptionType = withFont.getParameterTypes()[0];
            Object description = createFontDescription(descriptionType);
            if (description == null) {
                System.err.println("[ServerMMO HUD Layout] Could not construct font descriptor "
                        + descriptionType.getName() + "; nested types="
                        + java.util.Arrays.toString(descriptionType.getDeclaredClasses()));
                return Style.EMPTY;
            }
            return (Style) withFont.invoke(Style.EMPTY, description);
        } catch (ReflectiveOperationException | RuntimeException exception) {
            System.err.println("[ServerMMO HUD Layout] Could not create preview font style: " + exception);
            return Style.EMPTY;
        }
    }

    private static Object createFontDescription(Class<?> rootType) {
        Set<Class<?>> candidates = new LinkedHashSet<>();
        List<Class<?>> pending = new ArrayList<>();
        pending.add(rootType);
        while (!pending.isEmpty()) {
            Class<?> candidate = pending.remove(pending.size() - 1);
            if (!candidates.add(candidate)) continue;
            for (Class<?> nested : candidate.getDeclaredClasses()) pending.add(nested);
            Class<?>[] permitted = candidate.getPermittedSubclasses();
            if (permitted != null) java.util.Collections.addAll(pending, permitted);
        }
        for (Class<?> candidate : candidates) {
            if (!rootType.isAssignableFrom(candidate)) continue;
            for (Constructor<?> constructor : candidate.getDeclaredConstructors()) {
                Class<?>[] parameters = constructor.getParameterTypes();
                if (parameters.length == 1 && parameters[0].isAssignableFrom(Identifier.class)) {
                    try {
                        constructor.setAccessible(true);
                        return constructor.newInstance(SERVERMMO_FONT);
                    } catch (ReflectiveOperationException | RuntimeException ignored) {
                        // Try another resource-description factory.
                    }
                }
            }
            for (Method method : candidate.getDeclaredMethods()) {
                Class<?>[] parameters = method.getParameterTypes();
                if (Modifier.isStatic(method.getModifiers())
                        && rootType.isAssignableFrom(method.getReturnType())
                        && parameters.length == 1
                        && parameters[0].isAssignableFrom(Identifier.class)) {
                    try {
                        method.setAccessible(true);
                        return method.invoke(null, SERVERMMO_FONT);
                    } catch (ReflectiveOperationException | RuntimeException ignored) {
                        // Try another resource-description factory.
                    }
                }
            }
        }
        return null;
    }

    private static void drawHudGlyph(GuiGraphicsExtractor graphics, int codePoint, int x, int y) {
        String glyph = new String(Character.toChars(codePoint));
        Component component = Component.literal(glyph).withStyle(style -> SERVERMMO_STYLE);
        graphics.text(Minecraft.getInstance().font, component, x, y, TEXT_WHITE, false);
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        if (event.button() == 0) return true;
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double deltaX, double deltaY) {
        // Movement is applied from Fabric's after-drag event above; returning
        // true keeps other screen handlers from capturing the pointer.
        return dragging || super.mouseDragged(event, deltaX, deltaY);
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        return dragging || super.mouseReleased(event);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        HudPart target = hitTest(mouseX, mouseY);
        if (target == null) target = nearestPreviewPart(mouseX, mouseY);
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
        // In offline preview mode only the three bundled ServerMMO groups are
        // drag targets; vanilla layers underneath must not steal the selection.
        HudPart[] order = {
                HudPart.PREVIEW_PANEL, HudPart.PREVIEW_STATUS, HudPart.PREVIEW_SKILLS
        };
        for (HudPart part : order) {
            Bounds bounds = boundsFor(part, width, height).transformed(
                    HudLayoutConfig.get(part), width, height);
            if (bounds.contains(mouseX, mouseY)) return part;
        }
        return null;
    }

    private HudPart nearestPreviewPart(double mouseX, double mouseY) {
        HudPart nearest = null;
        double bestDistance = Double.POSITIVE_INFINITY;
        for (HudPart part : new HudPart[]{HudPart.PREVIEW_PANEL, HudPart.PREVIEW_STATUS, HudPart.PREVIEW_SKILLS}) {
            Bounds bounds = boundsFor(part, width, height).transformed(HudLayoutConfig.get(part), width, height);
            double dx = mouseX < bounds.left ? bounds.left - mouseX : mouseX > bounds.right ? mouseX - bounds.right : 0.0;
            double dy = mouseY < bounds.top ? bounds.top - mouseY : mouseY > bounds.bottom ? mouseY - bounds.bottom : 0.0;
            double distance = dx * dx + dy * dy;
            if (distance < bestDistance) {
                bestDistance = distance;
                nearest = part;
            }
        }
        return nearest;
    }

    private static Bounds boundsFor(HudPart part, int screenWidth, int screenHeight) {
        int cx = screenWidth / 2;
        int cy = screenHeight / 2;
        int w = screenWidth;
        int h = screenHeight;
        return switch (part) {
            case PREVIEW_PANEL -> new Bounds(cx - 132, 0, cx + 132, 145);
            case PREVIEW_STATUS -> new Bounds(cx - 280, h - 118, cx - 65, h - 72);
            case PREVIEW_SKILLS -> new Bounds(cx + 98, h - 106, cx + 270, h - 55);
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
