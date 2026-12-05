package com.oshee.isle;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Fabric mod entry point.
 *
 * On startup it extracts the embedded {@code isle/isle_layout.txt.gz} and
 * parses it into an {@link IsleLayout}, then registers a server-tick hook that
 * advances {@link IsleGenerator} and the {@code /flyingisle} command.
 */
public class IsleMod implements ModInitializer {

    public static final Logger LOGGER = LoggerFactory.getLogger("flying-isle");
    private static IsleGenerator generator;

    @Override
    public void onInitialize() {
        IsleLayout layout = loadLayout();
        generator = new IsleGenerator(layout);
        LOGGER.info("Flying Isle ready: {} blocks loaded ({} distinct states)",
                layout.count, layout.states.length);

        IsleCommand.register();

        ServerTickEvents.END_SERVER_TICK.register(level -> {
            if (generator != null) {
                generator.tick();
            }
        });

        ServerLifecycleEvents.END_SERVER.register(server -> {
            if (generator != null) {
                generator.cancel();
            }
        });
    }

    private IsleLayout loadLayout() {
        Path tmp = null;
        try (InputStream in = IsleMod.class.getResourceAsStream("/isle/isle_layout.txt.gz")) {
            if (in == null) {
                throw new IllegalStateException("isle/isle_layout.txt.gz not found in resources");
            }
            tmp = Files.createTempFile("isle_layout", ".gz");
            try (var out = Files.newOutputStream(tmp)) {
                in.transferTo(out);
            }
            LOGGER.info("Loaded isle layout from embedded resource");
            return IsleLayout.load(tmp);
        } catch (IOException e) {
            throw new UncheckedIOException("Failed to load island layout", e);
        } finally {
            if (tmp != null) {
                try {
                    Files.deleteIfExists(tmp);
                } catch (IOException ignored) {
                    // best-effort cleanup
                }
            }
        }
    }

    public static IsleGenerator generator() {
        return generator;
    }
}
