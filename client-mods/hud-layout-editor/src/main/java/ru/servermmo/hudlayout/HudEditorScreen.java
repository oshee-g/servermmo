package ru.servermmo.hudlayout;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.util.CommonColors;

/** In-game canvas: drag the selected preview; scroll to scale it. */
public final class HudEditorScreen extends Screen {
    private static final int PANEL_WIDTH = 214;
    private HudPart selected = HudPart.HOTBAR;
    private boolean dragging;
    private int canvasLeft;
    private int canvasTop;
    private int canvasRight;
    private int canvasBottom;

    public HudEditorScreen() {
        super(Component.literal("Редактор HUD"));
    }

    @Override
    protected void init() {
        clearWidgets();
        canvasLeft = PANEL_WIDTH + 16;
        canvasTop = 53;
        canvasRight = width - 14;
        canvasBottom = height - 58;

        for (int i = 0; i < HudPart.values().length; i++) {
            HudPart part = HudPart.values()[i];
            int col = i / 7;
            int row = i % 7;
            int x = 12 + col * 98;
            int y = 65 + row * 21;
            addRenderableWidget(Button.builder(Component.literal(label(part)), button -> selected = part)
                    .pos(x, y).size(92, 18).build());
        }

        addRenderableWidget(Button.builder(Component.literal("− Размер"), button -> changeScale(-0.1f))
                .pos(12, height - 58).size(92, 20).build());
        addRenderableWidget(Button.builder(Component.literal("+ Размер"), button -> changeScale(0.1f))
                .pos(110, height - 58).size(92, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Сбросить всё"), button -> HudLayoutConfig.reset())
                .pos(12, height - 34).size(92, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Готово"), button -> onClose())
                .pos(110, height - 34).size(92, 20).build());
    }

    private static String label(HudPart part) {
        return switch (part) {
            case HOTBAR -> "Хотбар";
            case HEALTH -> "Здоровье";
            case FOOD -> "Голод";
            case ARMOR -> "Броня";
            case AIR -> "Воздух";
            case MOUNT_HEALTH -> "Здоровье маунта";
            case INFO_BAR -> "Полоса опыта";
            case XP_LEVEL -> "Уровень опыта";
            case CROSSHAIR -> "Прицел";
            case BOSS_BAR -> "Полоса босса";
            case ACTIONBAR -> "Action bar / HUD";
            case SCOREBOARD -> "Табло";
            case PLAYER_LIST -> "Список игроков";
            case CHAT -> "Чат";
        };
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float delta) {
        // Minecraft 26.3 permits only one blur layer per frame; keep this
        // editor self-contained with a dark fill instead of extractBackground.
        graphics.fill(0, 0, width, height, 0xE6080B10);
        graphics.fill(0, 0, PANEL_WIDTH, height, 0xF0121721);
        graphics.fill(PANEL_WIDTH, 0, width, 42, 0xE018202B);
        graphics.text(font, "РЕДАКТОР HUD", 12, 12, 0xFFFFFFFF);
        graphics.text(font, "Выберите элемент • перетащите на холсте • колесо мыши меняет размер", PANEL_WIDTH + 14, 16, 0xFFE0E7F0);
        graphics.fill(canvasLeft, canvasTop, canvasRight, canvasBottom, 0xB010141B);
        drawGrid(graphics);
        drawPreview(graphics);
        drawFooter(graphics);
        super.extractRenderState(graphics, mouseX, mouseY, delta);
    }

    private void drawGrid(GuiGraphicsExtractor graphics) {
        int cx = (canvasLeft + canvasRight) / 2;
        int cy = (canvasTop + canvasBottom) / 2;
        for (int x = canvasLeft + 20; x < canvasRight; x += 24) {
            graphics.fill(x, canvasTop + 1, x + 1, canvasBottom - 1, 0x182E3A4C);
        }
        for (int y = canvasTop + 20; y < canvasBottom; y += 24) {
            graphics.fill(canvasLeft + 1, y, canvasRight - 1, y + 1, 0x182E3A4C);
        }
        graphics.fill(cx, canvasTop, cx + 1, canvasBottom, 0x5049A5FF);
        graphics.fill(canvasLeft, cy, canvasRight, cy + 1, 0x5049A5FF);
        graphics.text(font, "центр экрана", canvasLeft + 8, canvasTop + 7, 0xFF8293A8);
    }

    private void drawPreview(GuiGraphicsExtractor graphics) {
        HudLayoutConfig.Transform transform = HudLayoutConfig.get(selected).sanitized();
        int cx = (canvasLeft + canvasRight) / 2 + Math.round(transform.x);
        int cy = (canvasTop + canvasBottom) / 2 + Math.round(transform.y);
        int objectWidth = selected == HudPart.SCOREBOARD || selected == HudPart.CHAT || selected == HudPart.PLAYER_LIST ? 170 : 188;
        int objectHeight = selected == HudPart.HOTBAR ? 42 : selected == HudPart.BOSS_BAR ? 26 : 48;
        float scale = transform.scale;
        int w = Math.max(18, Math.round(objectWidth * scale));
        int h = Math.max(16, Math.round(objectHeight * scale));

        graphics.fill(cx - w / 2 - 3, cy - h / 2 - 3, cx + w / 2 + 3, cy + h / 2 + 3, 0xFF49A5FF);
        graphics.fill(cx - w / 2 - 1, cy - h / 2 - 1, cx + w / 2 + 1, cy + h / 2 + 1, 0xCC07101B);
        drawMockLayer(graphics, cx, cy, w, h);
        graphics.text(font, label(selected) + "  " + Math.round(scale * 100) + "%  (" + Math.round(transform.x) + ", " + Math.round(transform.y) + ")", canvasLeft + 12, canvasTop + 22, 0xFFFFFFFF);
    }

    private void drawMockLayer(GuiGraphicsExtractor graphics, int cx, int cy, int width, int height) {
        int left = cx - width / 2 + 5;
        int top = cy - height / 2 + 5;
        int right = cx + width / 2 - 5;
        int bottom = cy + height / 2 - 5;
        switch (selected) {
            case HOTBAR -> {
                int slot = Math.max(8, (right - left) / 9);
                for (int i = 0; i < 9; i++) {
                    int x = left + i * slot;
                    graphics.fill(x, top + 4, x + slot - 2, bottom - 2, i == 4 ? 0xFFB5A05E : 0xFF555B65);
                    graphics.fill(x + 2, top + 6, x + slot - 4, bottom - 4, 0xAA171B22);
                }
            }
            case HEALTH, FOOD, ARMOR, AIR, MOUNT_HEALTH, INFO_BAR, BOSS_BAR -> {
                graphics.fill(left, cy - 4, right, cy + 5, 0xFF343B45);
                graphics.fill(left + 1, cy - 3, left + Math.max(2, (right - left) * 3 / 4), cy + 4,
                        selected == HudPart.HEALTH || selected == HudPart.MOUNT_HEALTH ? 0xFFE94D57 : selected == HudPart.FOOD ? 0xFFE6A24A : 0xFF43B7DB);
                graphics.text(font, label(selected), left, top, 0xFFFFFFFF);
            }
            case CROSSHAIR -> {
                graphics.fill(cx - 12, cy, cx + 13, cy + 2, CommonColors.WHITE);
                graphics.fill(cx, cy - 12, cx + 2, cy + 13, CommonColors.WHITE);
            }
            case ACTIONBAR -> {
                graphics.text(font, "−12 ♥     ♥♥♥♥♥♥♥     ENERGY  85/100", left, cy - 4, 0xFFFFFFFF);
            }
            case SCOREBOARD -> {
                graphics.text(font, "SERVER MMO", left, top, 0xFFFFD86B);
                graphics.text(font, "Level     42", left, top + 11, 0xFFFFFFFF);
                graphics.text(font, "Coins   1.2k", left, top + 22, 0xFFFFFFFF);
            }
            case PLAYER_LIST -> {
                graphics.text(font, "Игроки онлайн:  12", left, top, 0xFFFFFFFF);
                graphics.text(font, "✦ PlayerOne     42", left, top + 12, 0xFF75D38A);
                graphics.text(font, "✦ PlayerTwo     38", left, top + 24, 0xFF75D38A);
            }
            case CHAT -> {
                graphics.text(font, "<Игрок> Привет!", left, top, 0xFFFFFFFF);
                graphics.text(font, "[Сервер] Добро пожаловать", left, top + 12, 0xFFB8C6D8);
                graphics.text(font, "Ваш уровень: 42", left, top + 24, 0xFFFFD86B);
            }
            case XP_LEVEL -> graphics.centeredText(font, "42", cx, cy - 4, 0xFF8DFF4E);
        }
    }

    private void drawFooter(GuiGraphicsExtractor graphics) {
        graphics.text(font, "Настройки применяются к настоящим слоям HUD только на этом клиенте. Сохранение: config/servermmo-hud-layout.json", canvasLeft + 12, height - 47, 0xFFBCC7D5);
        graphics.text(font, "Колесо мыши над холстом: масштаб • клавиша O открывает редактор", canvasLeft + 12, height - 32, 0xFF8293A8);
    }

    private void changeScale(float amount) {
        HudLayoutConfig.Transform transform = HudLayoutConfig.get(selected);
        transform.scale = Math.max(0.25f, Math.min(3.0f, transform.scale + amount));
        HudLayoutConfig.save();
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        if (super.mouseClicked(event, doubleClick)) return true;
        if (event.button() == 0 && inCanvas(event.x(), event.y())) {
            dragging = true;
            return true;
        }
        return false;
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double deltaX, double deltaY) {
        if (!dragging) return super.mouseDragged(event, deltaX, deltaY);
        HudLayoutConfig.Transform transform = HudLayoutConfig.get(selected);
        transform.x = Math.max(-2000.0f, Math.min(2000.0f, transform.x + (float) deltaX));
        transform.y = Math.max(-2000.0f, Math.min(2000.0f, transform.y + (float) deltaY));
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
        if (inCanvas(mouseX, mouseY)) {
            changeScale(verticalAmount > 0 ? 0.1f : -0.1f);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, horizontalAmount, verticalAmount);
    }

    private boolean inCanvas(double x, double y) {
        return x >= canvasLeft && x <= canvasRight && y >= canvasTop && y <= canvasBottom;
    }

    @Override
    public void onClose() {
        HudLayoutConfig.save();
        Minecraft.getInstance().gui.setScreen(null);
    }
}
