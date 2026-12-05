package com.oshee.isle;

import net.minecraft.world.level.block.state.BlockState;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.zip.GZIPInputStream;

/**
 * The island's final block map, loaded once from the embedded
 * {@code isle/isle_layout.txt.gz} resource.
 *
 * Each line is {@code x y z state}. Coordinates are already baked to the
 * player-relative placement the mod uses (island base 10 blocks above the
 * player's feet), so the generator only needs to offset by the player
 * position.
 *
 * To keep memory low, positions and state indices are stored in flat int
 * arrays; the distinct {@link BlockState}s (only ~55 for this island) are
 * resolved once into a small array.
 */
public final class IsleLayout {

    public int[] x;
    public int[] y;
    public int[] z;
    public int[] stateIdx;
    public BlockState[] states;
    public int count;

    public static IsleLayout load(Path gzFile) throws IOException {
        // Pass 1: distinct states + total block count.
        LinkedHashSet<String> stateSet = new LinkedHashSet<>();
        int count = 0;
        try (BufferedReader reader = open(gzFile)) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.isEmpty()) continue;
                count++;
                int lastSpace = line.lastIndexOf(' ');
                if (lastSpace > 0) {
                    stateSet.add(line.substring(lastSpace + 1));
                }
            }
        }

        String[] stateStrs = stateSet.toArray(new String[0]);
        Map<String, Integer> stateIndex = new HashMap<>();
        for (int i = 0; i < stateStrs.length; i++) {
            stateIndex.put(stateStrs[i], i);
        }
        BlockState[] states = new BlockState[stateStrs.length];
        for (int i = 0; i < stateStrs.length; i++) {
            states[i] = BlockStateParser.parse(stateStrs[i]);
        }

        // Pass 2: fill the position/state arrays.
        int[] xs = new int[count];
        int[] ys = new int[count];
        int[] zs = new int[count];
        int[] ss = new int[count];
        int i = 0;
        try (BufferedReader reader = open(gzFile)) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.isEmpty()) continue;
                String[] t = line.split(" ", 4);
                xs[i] = Integer.parseInt(t[0]);
                ys[i] = Integer.parseInt(t[1]);
                zs[i] = Integer.parseInt(t[2]);
                ss[i] = stateIndex.get(t[3]);
                i++;
            }
        }
        if (i != count) {
            throw new IOException("layout line count mismatch: " + i + " vs " + count);
        }

        IsleLayout layout = new IsleLayout();
        layout.x = xs;
        layout.y = ys;
        layout.z = zs;
        layout.stateIdx = ss;
        layout.states = states;
        layout.count = count;
        return layout;
    }

    private static BufferedReader open(Path gzFile) throws IOException {
        return new BufferedReader(new InputStreamReader(
                new GZIPInputStream(Files.newInputStream(gzFile)), StandardCharsets.UTF_8));
    }
}
