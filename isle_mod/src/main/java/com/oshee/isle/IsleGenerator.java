package com.oshee.isle;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.BlockPos;
import net.minecraft.world.level.block.state.BlockState;

import java.util.UUID;

/**
 * Places the island into the world, directly via the block API, spread over
 * multiple ticks so the server never freezes.
 *
 * This replaces the command/scoreboard/forceload datapack: blocks are written
 * straight into chunk storage, so they persist regardless of chunk loading -
 * no forceloading, no relative-coordinate parsing, no tick-tag dependency.
 */
public class IsleGenerator {

    /** How many blocks to place per server tick while generating. */
    private static final int BLOCKS_PER_TICK = 5000;

    private final IsleLayout layout;

    private ServerLevel level;
    private BlockPos origin;
    private ServerPlayer player;
    private int index = 0;
    private boolean running = false;

    public IsleGenerator(IsleLayout layout) {
        this.layout = layout;
    }

    public IsleLayout getLayout() {
        return layout;
    }

    public boolean isRunning() {
        return running;
    }

    /** The capture origin (player feet) used for the current/last generation. */
    public BlockPos origin() {
        return origin;
    }

    public String status() {
        if (!running) return "idle";
        return "generating " + index + " / " + layout.count;
    }

    /** Begin (or restart) generation centered on the player's feet. */
    public void start(ServerLevel level, BlockPos origin, ServerPlayer player) {
        if (running) return;
        if (layout == null || layout.count == 0) return;
        this.level = level;
        this.origin = origin;
        this.player = player;
        this.index = 0;
        this.running = true;
    }

    public void cancel() {
        running = false;
        level = null;
        origin = null;
        player = null;
    }

    /** Called once per server tick while running. */
    public void tick() {
        if (!running || level == null || layout == null) return;

        int n = layout.count;
        int end = Math.min(index + BLOCKS_PER_TICK, n);

        int[] xs = layout.x;
        int[] ys = layout.y;
        int[] zs = layout.z;
        int[] ss = layout.stateIdx;
        BlockState[] states = layout.states;

        int ox = origin.getX();
        int oy = origin.getY();
        int oz = origin.getZ();

        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int i = index; i < end; i++) {
            pos.set(ox + xs[i], oy + ys[i], oz + zs[i]);
            level.setBlock(pos, states[ss[i]], 3);
        }
        index = end;

        if (index >= n) {
            running = false;
            notifyDone();
        }
    }

    private void notifyDone() {
        UUID recipient = player != null ? player.getUUID() : net.minecraft.Util.NIL_UUID;
        String msg = "[Flying Isle] Done - " + layout.count
                + " blocks placed above you. /flyingisle visit to teleport to the top.";
        if (level != null) {
            level.sendMessage(Component.literal(msg), recipient);
        }
    }
}
