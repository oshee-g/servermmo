package com.oshee.isle;

import com.mojang.brigadier.context.CommandSourceStack;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.BlockPos;

/**
 * Registers the {@code /flyingisle} command:
 *   /flyingisle generate  - place the island above the player (base +10)
 *   /flyingisle status    - show generation progress / block count
 *   /flyingisle visit     - teleport the player to the island top
 *   /flyingisle cancel    - stop an in-progress generation
 */
public final class IsleCommand {

    private IsleCommand() {
    }

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, env) ->
                dispatcher.register(Commands.literal("flyingisle")
                        .then(Commands.literal("generate").executes(ctx -> {
                            IsleGenerator gen = IsleMod.generator();
                            if (gen == null || gen.getLayout() == null) {
                                return fail(ctx, "mod not ready / layout missing");
                            }
                            if (gen.isRunning()) {
                                return fail(ctx, "already generating: " + gen.status());
                            }
                            ServerPlayer player = ctx.getSource().getPlayerOrException();
                            BlockPos origin = new BlockPos(
                                    player.getX(), player.getY(), player.getZ());
                            gen.start(player.getServerLevel(), origin, player);
                            ok(ctx, "Generating the island above you (base +10). /flyingisle status");
                            return 1;
                        }))
                        .then(Commands.literal("status").executes(ctx -> {
                            IsleGenerator gen = IsleMod.generator();
                            String s;
                            if (gen == null) {
                                s = "mod not ready";
                            } else if (gen.getLayout() == null) {
                                s = "layout missing";
                            } else if (gen.isRunning()) {
                                s = gen.status();
                            } else {
                                s = "idle, " + gen.getLayout().count + " blocks loaded";
                            }
                            ok(ctx, "[Flying Isle] " + s);
                            return 1;
                        }))
                        .then(Commands.literal("visit").executes(ctx -> {
                            ServerPlayer player = ctx.getSource().getPlayerOrException();
                            IsleGenerator gen = IsleMod.generator();
                            if (gen != null && gen.getLayout() != null && gen.origin() != null) {
                                // 100 blocks above the capture origin, same X/Z.
                                BlockPos top = gen.origin().offset(0, 100, 0);
                                player.teleportTo(player.getServerLevel(),
                                        top.getX() + 0.5, top.getY(), top.getZ() + 0.5,
                                        0f, 0f);
                                ok(ctx, "Teleported to the island top.");
                            } else {
                                return fail(ctx, "run /flyingisle generate first");
                            }
                            return 1;
                        }))
                        .then(Commands.literal("cancel").executes(ctx -> {
                            IsleGenerator gen = IsleMod.generator();
                            if (gen != null && gen.isRunning()) {
                                gen.cancel();
                                ok(ctx, "Generation cancelled.");
                            } else {
                                ok(ctx, "Nothing to cancel.");
                            }
                            return 1;
                        }))));
    }

    private static int ok(CommandSourceStack ctx, String message) {
        ctx.sendSuccess(() -> Component.literal(message), false);
        return 1;
    }

    private static int fail(CommandSourceStack ctx, String message) {
        ctx.sendFailure(Component.literal("[Flying Isle] " + message));
        return 0;
    }
}
