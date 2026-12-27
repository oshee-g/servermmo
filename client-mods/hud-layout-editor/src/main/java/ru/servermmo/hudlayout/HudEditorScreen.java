package ru.servermmo.hudlayout;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.client.renderer.RenderPipelines;

/** Transparent PNG workshop for composing a personal HUD mockup. */
public final class HudEditorScreen extends Screen {
    private static final int WHITE = 0xFFFFFFFF;
    private static final int GOLD = 0xFFFFD34E;
    private static final int WORKSHOP_WIDTH = 350;
    private static final int TILE_WIDTH = 162;
    private static final int TILE_HEIGHT = 82;
    private static final int TILE_GAP = 8;
    private static final int TILE_ROW_STEP = TILE_HEIGHT + TILE_GAP;

    private boolean workshopOpen;
    private int scrollRow;
    private HudLayoutConfig.PlacedImage selected;
    private HudLayoutConfig.PlacedImage dragging;
    private double previousMouseX;
    private double previousMouseY;

    public HudEditorScreen() {
        super(Component.literal("ServerMMO HUD Workshop"));
    }

    @Override
    protected void init() {
        // The workshop is drawn directly over the live game; no menu background.
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float delta) {
        // Suppress vanilla's blurred background explicitly.
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float delta) {
        for (HudLayoutConfig.PlacedImage image : HudLayoutConfig.images()) {
            HudWorkshopAssets.Asset asset = HudWorkshopAssets.find(image.fileName);
            if (asset != null) drawPlacedImage(graphics, image, asset);
        }

        HudLayoutConfig.PlacedImage hoveredImage = imageAt(mouseX, mouseY);
        HudLayoutConfig.PlacedImage focus = hoveredImage == null ? selected : hoveredImage;
        if (focus != null) drawSelection(graphics, focus);

        drawWorkshopButton(graphics, mouseX, mouseY);
        if (workshopOpen) drawWorkshop(graphics, mouseX, mouseY);
        graphics.text(Minecraft.getInstance().font,
                "PNG можно перетаскивать; колесо — размер; ПКМ — удалить",
                10, height - 18, 0xFFE8E8E8, true);
    }

    private void drawWorkshopButton(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        int x = width - 142;
        int y = 10;
        boolean hovered = inside(mouseX, mouseY, x, y, 132, 26);
        graphics.fill(x, y, x + 132, y + 26, hovered ? 0xE0445368 : 0xD8212B38);
        outline(graphics, x, y, x + 132, y + 26, hovered ? GOLD : 0xFF9BA9B8);
        graphics.text(Minecraft.getInstance().font, "Мастерская", x + 18, y + 8, WHITE, true);
    }

    private void drawWorkshop(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        int panelX = width - WORKSHOP_WIDTH;
        int panelY = 42;
        int panelBottom = height - 8;
        graphics.fill(panelX, panelY, width, panelBottom, 0xF0141A23);
        outline(graphics, panelX, panelY, width, panelBottom, 0xFF64758A);
        graphics.text(Minecraft.getInstance().font, "PNG ресурспака — нажми, чтобы добавить", panelX + 10, panelY + 10, WHITE, true);

        int gridTop = panelY + 34;
        int availableHeight = Math.max(TILE_HEIGHT, panelBottom - gridTop - 8);
        int visibleRows = Math.max(1, availableHeight / TILE_ROW_STEP);
        int columns = 2;
        int contentX = panelX + 8;
        int bottom = panelBottom - 8;
        var assets = HudWorkshopAssets.all();
        for (int i = 0; i < assets.size(); i++) {
            int row = i / columns - scrollRow;
            int column = i % columns;
            int x = contentX + column * (TILE_WIDTH + TILE_GAP);
            int y = gridTop + row * TILE_ROW_STEP;
            if (row < 0 || row >= visibleRows || y + TILE_HEIGHT > bottom) continue;
            HudWorkshopAssets.Asset asset = assets.get(i);
            boolean hovered = inside(mouseX, mouseY, x, y, TILE_WIDTH, TILE_HEIGHT);
            graphics.fill(x, y, x + TILE_WIDTH, y + TILE_HEIGHT, hovered ? 0xFF344255 : 0xFF222B36);
            outline(graphics, x, y, x + TILE_WIDTH, y + TILE_HEIGHT, hovered ? GOLD : 0xFF526174);
            drawThumbnail(graphics, asset, x + 5, y + 4, TILE_WIDTH - 10, TILE_HEIGHT - 25);
            graphics.text(Minecraft.getInstance().font, asset.label(), x + 6, y + TILE_HEIGHT - 15,
                    hovered ? 0xFFFFE09A : 0xFFE2E8EF, false);
        }
        if (assets.size() > visibleRows * columns) {
            graphics.text(Minecraft.getInstance().font, "Колёсико: прокрутить список",
                    panelX + 10, panelBottom - 20, 0xFFB9C4D0, false);
        }
    }

    private void drawThumbnail(GuiGraphicsExtractor graphics, HudWorkshopAssets.Asset asset,
                               int x, int y, int boxWidth, int boxHeight) {
        float scale = Math.min(boxWidth / (float) asset.width(), boxHeight / (float) asset.height());
        float imageWidth = asset.width() * scale;
        float imageHeight = asset.height() * scale;
        graphics.pose().pushMatrix();
        graphics.pose().translate(x + (boxWidth - imageWidth) / 2.0f, y + (boxHeight - imageHeight) / 2.0f);
        graphics.pose().scale(scale);
        blitImage(graphics, asset);
        graphics.pose().popMatrix();
    }

    private void drawPlacedImage(GuiGraphicsExtractor graphics, HudLayoutConfig.PlacedImage image,
                                 HudWorkshopAssets.Asset asset) {
        float scale = displayScale(asset) * image.sanitized().scale;
        graphics.pose().pushMatrix();
        graphics.pose().translate(image.x, image.y);
        graphics.pose().scale(scale);
        blitImage(graphics, asset);
        graphics.pose().popMatrix();
    }

    private void blitImage(GuiGraphicsExtractor graphics, HudWorkshopAssets.Asset asset) {
        graphics.blit(RenderPipelines.GUI_TEXTURED, asset.texture(),
                0, 0, 0.0f, 0.0f, asset.width(), asset.height(), asset.width(), asset.height());
    }

    private void drawSelection(GuiGraphicsExtractor graphics, HudLayoutConfig.PlacedImage image) {
        HudWorkshopAssets.Asset asset = HudWorkshopAssets.find(image.fileName);
        if (asset == null) return;
        Bounds bounds = imageBounds(image, asset);
        graphics.fill(bounds.left, bounds.top, bounds.right, bounds.bottom, 0x18FFD34E);
        outline(graphics, bounds.left, bounds.top, bounds.right, bounds.bottom, GOLD);
        graphics.text(Minecraft.getInstance().font, asset.label(), Math.max(2, bounds.left),
                Math.max(2, bounds.top - 11), GOLD, true);
    }

    private void outline(GuiGraphicsExtractor graphics, int left, int top, int right, int bottom, int color) {
        graphics.fill(left, top, right, top + 2, color);
        graphics.fill(left, bottom - 2, right, bottom, color);
        graphics.fill(left, top, left + 2, bottom, color);
        graphics.fill(right - 2, top, right, bottom, color);
    }

    private HudLayoutConfig.PlacedImage imageAt(double mouseX, double mouseY) {
        var images = HudLayoutConfig.images();
        for (int i = images.size() - 1; i >= 0; i--) {
            HudLayoutConfig.PlacedImage image = images.get(i);
            HudWorkshopAssets.Asset asset = HudWorkshopAssets.find(image.fileName);
            if (asset != null && imageBounds(image, asset).contains(mouseX, mouseY)) return image;
        }
        return null;
    }

    private Bounds imageBounds(HudLayoutConfig.PlacedImage image, HudWorkshopAssets.Asset asset) {
        float scale = displayScale(asset) * image.sanitized().scale;
        return new Bounds(Math.round(image.x), Math.round(image.y),
                Math.round(image.x + asset.width() * scale),
                Math.round(image.y + asset.height() * scale));
    }

    private float displayScale(HudWorkshopAssets.Asset asset) {
        return Math.min(3.0f, Math.min(220.0f / asset.width(), 150.0f / asset.height()));
    }

    private int assetAt(double mouseX, double mouseY) {
        if (!workshopOpen) return -1;
        int panelX = width - WORKSHOP_WIDTH;
        int panelY = 42;
        int panelBottom = height - 8;
        int gridTop = panelY + 34;
        int visibleRows = Math.max(1, Math.max(TILE_HEIGHT, panelBottom - gridTop - 8) / TILE_ROW_STEP);
        int columns = 2;
        int localX = (int) mouseX - (panelX + 8);
        int localY = (int) mouseY - gridTop;
        if (localX < 0 || localY < 0) return -1;
        int columnStep = TILE_WIDTH + TILE_GAP;
        int row = localY / TILE_ROW_STEP;
        int column = localX / columnStep;
        if (row >= visibleRows || column >= columns || localX % columnStep >= TILE_WIDTH
                || localY % TILE_ROW_STEP >= TILE_HEIGHT) return -1;
        int index = (row + scrollRow) * columns + column;
        return index >= 0 && index < HudWorkshopAssets.all().size() ? index : -1;
    }

    private boolean insideButton(double mouseX, double mouseY) {
        return inside(mouseX, mouseY, width - 142, 10, 132, 26);
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        double mouseX = event.x();
        double mouseY = event.y();
        if (event.button() == 1) {
            HudLayoutConfig.PlacedImage image = imageAt(mouseX, mouseY);
            if (image != null) {
                HudLayoutConfig.removeImage(image);
                if (selected == image) selected = null;
                if (dragging == image) dragging = null;
                return true;
            }
            return true;
        }
        if (event.button() != 0) return super.mouseClicked(event, doubleClick);
        if (insideButton(mouseX, mouseY)) {
            workshopOpen = !workshopOpen;
            return true;
        }
        int assetIndex = assetAt(mouseX, mouseY);
        if (assetIndex >= 0) {
            HudWorkshopAssets.Asset asset = HudWorkshopAssets.all().get(assetIndex);
            float scale = displayScale(asset);
            float drawnWidth = asset.width() * scale;
            float drawnHeight = asset.height() * scale;
            selected = HudLayoutConfig.addImage(asset.fileName(),
                    (width - drawnWidth) / 2.0f, (height - drawnHeight) / 2.0f);
            workshopOpen = false;
            return true;
        }
        HudLayoutConfig.PlacedImage image = imageAt(mouseX, mouseY);
        if (image != null) {
            selected = image;
            dragging = image;
            previousMouseX = mouseX;
            previousMouseY = mouseY;
            return true;
        }
        selected = null;
        return true;
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double deltaX, double deltaY) {
        if (dragging == null) return super.mouseDragged(event, deltaX, deltaY);
        double moveX = event.x() - previousMouseX;
        double moveY = event.y() - previousMouseY;
        if (moveX == 0.0 && deltaX != 0.0) moveX = deltaX;
        if (moveY == 0.0 && deltaY != 0.0) moveY = deltaY;
        previousMouseX = event.x();
        previousMouseY = event.y();
        dragging.x = clamp(dragging.x + (float) moveX, -4000.0f, 4000.0f);
        dragging.y = clamp(dragging.y + (float) moveY, -4000.0f, 4000.0f);
        return true;
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        if (event.button() == 0 && dragging != null) {
            dragging = null;
            HudLayoutConfig.save();
            return true;
        }
        return super.mouseReleased(event);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        if (workshopOpen && inside(mouseX, mouseY, width - WORKSHOP_WIDTH, 42, WORKSHOP_WIDTH, height - 50)) {
            int panelBottom = height - 8;
            int gridTop = 42 + 34;
            int visibleRows = Math.max(1, Math.max(TILE_HEIGHT, panelBottom - gridTop - 8) / TILE_ROW_STEP);
            int totalRows = (HudWorkshopAssets.all().size() + 1) / 2;
            scrollRow = clamp(scrollRow + (verticalAmount < 0 ? 1 : -1), 0, Math.max(0, totalRows - visibleRows));
            return true;
        }
        HudLayoutConfig.PlacedImage image = imageAt(mouseX, mouseY);
        if (image != null) {
            selected = image;
            image.scale = clamp(image.scale + (verticalAmount > 0 ? 0.1f : -0.1f), 0.1f, 6.0f);
            HudLayoutConfig.save();
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, horizontalAmount, verticalAmount);
    }

    private static boolean inside(double x, double y, int left, int top, int width, int height) {
        return x >= left && x <= left + width && y >= top && y <= top + height;
    }

    private static float clamp(float value, float min, float max) {
        return Math.max(min, Math.min(max, value));
    }

    private static int clamp(int value, int min, int max) {
        return Math.max(min, Math.min(max, value));
    }

    private record Bounds(int left, int top, int right, int bottom) {
        boolean contains(double x, double y) {
            return x >= left && x <= right && y >= top && y <= bottom;
        }
    }

    @Override
    public void onClose() {
        HudLayoutConfig.save();
        Minecraft.getInstance().gui.setScreen(null);
    }
}
