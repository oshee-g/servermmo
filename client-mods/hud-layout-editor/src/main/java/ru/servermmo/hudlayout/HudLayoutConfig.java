package ru.servermmo.hudlayout;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.EnumMap;
import java.util.Map;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.minecraft.client.Minecraft;

/** Per-client settings; never sent to a server. */
public final class HudLayoutConfig {
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final EnumMap<HudPart, Transform> TRANSFORMS = new EnumMap<>(HudPart.class);
    private static Path file;

    private HudLayoutConfig() {}

    public static void load() {
        file = Minecraft.getInstance().gameDirectory.toPath().resolve("config/servermmo-hud-layout.json");
        for (HudPart part : HudPart.values()) TRANSFORMS.put(part, new Transform());
        if (!Files.isRegularFile(file)) return;
        try {
            Stored stored = GSON.fromJson(Files.readString(file), Stored.class);
            if (stored != null && stored.parts != null) {
                for (HudPart part : HudPart.values()) {
                    Transform transform = stored.parts.get(part.name());
                    if (transform != null) TRANSFORMS.put(part, transform.sanitized());
                }
            }
        } catch (IOException | RuntimeException exception) {
            System.err.println("[ServerMMO HUD Layout] Could not read config: " + exception.getMessage());
        }
    }

    public static Transform get(HudPart part) {
        return TRANSFORMS.computeIfAbsent(part, ignored -> new Transform());
    }

    public static void save() {
        if (file == null) return;
        Stored stored = new Stored();
        for (Map.Entry<HudPart, Transform> entry : TRANSFORMS.entrySet()) {
            stored.parts.put(entry.getKey().name(), entry.getValue().sanitized());
        }
        try {
            Files.createDirectories(file.getParent());
            Files.writeString(file, GSON.toJson(stored));
        } catch (IOException exception) {
            System.err.println("[ServerMMO HUD Layout] Could not save config: " + exception.getMessage());
        }
    }

    public static void reset() {
        for (HudPart part : HudPart.values()) TRANSFORMS.put(part, new Transform());
        save();
    }

    public static final class Transform {
        public float x;
        public float y;
        public float scale = 1.0f;

        public Transform() {}

        public Transform(float x, float y, float scale) {
            this.x = x;
            this.y = y;
            this.scale = scale;
        }

        public Transform sanitized() {
            return new Transform(clamp(x, -2000.0f, 2000.0f), clamp(y, -2000.0f, 2000.0f), clamp(scale, 0.25f, 3.0f));
        }

        private static float clamp(float value, float min, float max) {
            if (!Float.isFinite(value)) return min == 0.25f ? 1.0f : 0.0f;
            return Math.max(min, Math.min(max, value));
        }
    }

    private static final class Stored {
        Map<String, Transform> parts = new java.util.LinkedHashMap<>();
    }
}
